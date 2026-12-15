import os, sys, sqlite3, secrets
from pathlib import Path
from functools import wraps
from flask import Flask, render_template, request, jsonify, session, abort
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.exceptions import HTTPException
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'database'))
from database import connect_db, init_db
app = Flask(__name__,template_folder=str(ROOT/'frontend/templates'),static_folder=str(ROOT/'frontend/static'))
app.secret_key = os.getenv('SECRET_KEY') or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', MAX_CONTENT_LENGTH=16384)
init_db()

@app.errorhandler(HTTPException)
def error(e):
    return jsonify(message=e.description), e.code

@app.before_request
def protect():
    if request.path.startswith('/api/') and request.method not in ('GET','HEAD','OPTIONS'):
        if not request.is_json:
            abort(415,'JSON required')
        if not session.get('csrf') or not secrets.compare_digest(session['csrf'],request.headers.get('X-CSRF-Token','')):
            abort(403,'Invalid CSRF token; reload the page')

def body():
    d=request.get_json(silent=True)
    if not isinstance(d,dict): abort(400,'Invalid JSON')
    return d

def text(d,key,limit=150):
    v=d.get(key)
    if not isinstance(v,str) or not v.strip() or len(v)>limit: abort(400,'Invalid '+key)
    return v.strip()

def number(d,key,maximum=99):
    v=d.get(key)
    if type(v) is not int or not 1<=v<=maximum: abort(400,'Invalid '+key)
    return v

def access(admin=False):
    def decorate(fn):
        @wraps(fn)
        def wrapped(*a,**kw):
            if not session.get('uid'): abort(401,'Please log in')
            if admin and session.get('role')!='admin': abort(403,'Administrator only')
            return fn(*a,**kw)
        return wrapped
    return decorate

def rows(c,q,args=()): return [dict(r) for r in c.execute(q,args)]
def ok(message='Saved',**kw): return jsonify(message=message,**kw)
def uid(): return session['uid']
def order(c,i):
    r=c.execute('SELECT * FROM orders WHERE id=?',(i,)).fetchone()
    if not r or (session['role']!='admin' and r['user_id']!=uid()): abort(404,'Order not found')
    return r

@app.get('/')
def home():
    session.setdefault('csrf',secrets.token_hex(32))
    return render_template('index.html',csrf=session['csrf'])

@app.get('/health')
def health():
    with connect_db() as c: c.execute('SELECT 1')
    return jsonify(status='running')

@app.post('/api/register')
def register():
    d=body(); name=text(d,'name'); email=text(d,'email').lower(); password=text(d,'password',128)
    if '@' not in email or len(password)<8: abort(400,'Valid email and password of at least 8 characters required')
    if email=='admin@example.com': abort(400,'Reserved email')
    try:
        with connect_db() as c: c.execute('INSERT INTO users(name,email,password_hash) VALUES(?,?,?)',(name,email,generate_password_hash(password)))
    except sqlite3.IntegrityError: abort(409,'Email already registered')
    return ok('Registration successful'),201

@app.post('/api/login')
def login():
    d=body()
    with connect_db() as c: u=c.execute('SELECT * FROM users WHERE email=?',(text(d,'email').lower(),)).fetchone()
    if not u or not check_password_hash(u['password_hash'],text(d,'password',128)): abort(401,'Invalid credentials')
    session.clear(); session.update(uid=u['id'],role=u['role'],csrf=secrets.token_hex(32))
    return ok('Logged in',csrf=session['csrf'])

@app.post('/api/logout')
def logout():
    session.clear(); session['csrf']=secrets.token_hex(32)
    return ok('Logged out',csrf=session['csrf'])

@app.route('/api/profile',methods=['GET','PUT'])
@access()
def profile():
    with connect_db() as c:
        if request.method=='PUT':
            d=body(); c.execute('UPDATE users SET name=?,phone=? WHERE id=?',(text(d,'name'),text(d,'phone',30),uid()))
        return jsonify(dict(c.execute('SELECT id,name,email,phone,role FROM users WHERE id=?',(uid(),)).fetchone()))

@app.get('/api/restaurants')
def restaurants():
    with connect_db() as c: return jsonify(rows(c,'SELECT * FROM restaurants ORDER BY id'))

@app.post('/api/restaurants')
@app.put('/api/restaurants/<int:i>')
@access(True)
def save_restaurant(i=None):
    d=body(); vals=(text(d,'name'),text(d,'location'),text(d,'description',500))
    try:
        with connect_db() as c:
            if i is None: c.execute('INSERT INTO restaurants(name,location,description) VALUES(?,?,?)',vals)
            elif not c.execute('UPDATE restaurants SET name=?,location=?,description=? WHERE id=?',(*vals,i)).rowcount: abort(404,'Restaurant not found')
    except sqlite3.IntegrityError: abort(409,'Restaurant name already exists')
    return ok()

@app.get('/api/menu')
def menu():
    with connect_db() as c: return jsonify(rows(c,'SELECT menu.*,restaurants.name AS restaurant FROM menu JOIN restaurants ON restaurants.id=menu.restaurant_id'))

def cart_rows(c):
    return rows(c,'SELECT cart.id,cart.quantity,menu.name,menu.price FROM cart JOIN menu ON menu.id=cart.food_id WHERE user_id=?',(uid(),))

@app.route('/api/cart',methods=['GET','POST'])
@access()
def cart():
    with connect_db() as c:
        if request.method=='POST':
            d=body(); food=number(d,'food_id',1000000); qty=number(d,'quantity')
            if not c.execute('SELECT 1 FROM menu WHERE id=?',(food,)).fetchone(): abort(404,'Food not found')
            c.execute('INSERT INTO cart(user_id,food_id,quantity) VALUES(?,?,?) ON CONFLICT(user_id,food_id) DO UPDATE SET quantity=MIN(99,quantity+excluded.quantity)',(uid(),food,qty))
        items=cart_rows(c)
        return jsonify(items=items,total=sum(x['price']*x['quantity'] for x in items))

@app.route('/api/cart/<int:i>',methods=['PUT','DELETE'])
@access()
def change_cart(i):
    with connect_db() as c:
        if request.method=='PUT': result=c.execute('UPDATE cart SET quantity=? WHERE id=? AND user_id=?',(number(body(),'quantity'),i,uid()))
        else: result=c.execute('DELETE FROM cart WHERE id=? AND user_id=?',(i,uid()))
        if not result.rowcount: abort(404,'Cart item not found')
    return ok()

@app.route('/api/orders',methods=['GET','POST'])
@access()
def orders():
    with connect_db() as c:
        if request.method=='POST':
            address=text(body(),'address',500)
            c.execute('BEGIN IMMEDIATE')
            items=rows(c,'SELECT cart.food_id,cart.quantity,menu.name,menu.price FROM cart JOIN menu ON menu.id=cart.food_id WHERE user_id=?',(uid(),))
            if not items: abort(400,'Cart is empty')
            total=sum(x['price']*x['quantity'] for x in items)
            i=c.execute('INSERT INTO orders(user_id,total,address) VALUES(?,?,?)',(uid(),total,address)).lastrowid
            c.executemany('INSERT INTO order_items(order_id,food_id,name,quantity,price) VALUES(?,?,?,?,?)',[(i,x['food_id'],x['name'],x['quantity'],x['price']) for x in items])
            c.execute('INSERT INTO payments(order_id,amount,status) VALUES(?,?,?)',(i,total,'Pending'))
            c.execute('DELETE FROM cart WHERE user_id=?',(uid(),))
            return ok('Order created',order_id=i,total=total),201
        q='SELECT orders.*,payments.status AS payment_status FROM orders JOIN payments ON payments.order_id=orders.id'
        result=rows(c,q+' ORDER BY orders.id DESC') if session['role']=='admin' else rows(c,q+' WHERE user_id=? ORDER BY orders.id DESC',(uid(),))
        for r in result: r['items']=rows(c,'SELECT name,quantity,price FROM order_items WHERE order_id=?',(r['id'],))
        return jsonify(result)

@app.route('/api/payment/<int:i>',methods=['GET','POST'])
@access()
def payment(i):
    with connect_db() as c:
        if request.method=='POST': c.execute('BEGIN IMMEDIATE')
        r=order(c,i)
        if request.method=='POST':
            if r['user_id']!=uid(): abort(403,'Only the customer can pay')
            p=c.execute('SELECT status FROM payments WHERE order_id=?',(i,)).fetchone()
            if p['status']!='Paid':
                success=body().get('success')
                if type(success) is not bool: abort(400,'Select simulated result')
                c.execute('UPDATE payments SET status=? WHERE order_id=?',('Paid' if success else 'Failed',i))
                if success: c.execute("UPDATE orders SET status='Confirmed' WHERE id=?",(i,))
        return jsonify(dict(c.execute('SELECT * FROM payments WHERE order_id=?',(i,)).fetchone()))

@app.get('/api/tracking/<int:i>')
@access()
def tracking(i):
    with connect_db() as c: return jsonify(status=order(c,i)['status'])

@app.patch('/api/tracking/<int:i>')
@access(True)
def update_tracking(i):
    with connect_db() as c:
        c.execute('BEGIN IMMEDIATE'); r=order(c,i)
        if r['status']!='Confirmed' or body().get('status')!='Preparing': abort(400,'Only confirmed orders can move to Preparing')
        c.execute("UPDATE orders SET status='Preparing' WHERE id=?",(i,))
    return ok()

@app.get('/api/delivery/<int:i>')
@access()
def delivery(i):
    with connect_db() as c:
        r=order(c,i); return jsonify({k:r[k] for k in ('delivery_person','delivery_phone','delivery_status')})

@app.route('/api/delivery/<int:i>',methods=['POST','PATCH'])
@access(True)
def update_delivery(i):
    d=body()
    with connect_db() as c:
        c.execute('BEGIN IMMEDIATE'); r=order(c,i)
        if request.method=='POST':
            if r['status']!='Preparing' or r['delivery_status'] not in ('Unassigned','Assigned'): abort(400,'Order must be preparing')
            c.execute("UPDATE orders SET delivery_person=?,delivery_phone=?,delivery_status='Assigned' WHERE id=?",(text(d,'name'),text(d,'phone',30),i))
        else:
            target=d.get('status'); allowed={'Assigned':'Out for delivery','Out for delivery':'Delivered'}
            if allowed.get(r['delivery_status'])!=target or target is None: abort(400,'Invalid delivery transition')
            c.execute('UPDATE orders SET status=?,delivery_status=? WHERE id=?',(target,target,i))
    return ok()

if __name__=='__main__': app.run(port=5000,debug=False)