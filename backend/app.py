from flask import Flask, render_template, request, jsonify
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "database"))

from database import connect_db, init_db

app = Flask(
    __name__,
    template_folder=str(ROOT / "frontend/templates"),
    static_folder=str(ROOT / "frontend/static")
)

init_db()


@app.route("/")
def home():
    return render_template("index.html")


# View food menu
@app.route("/api/menu", methods=["GET"])
def menu():
    with connect_db() as conn:
        foods = conn.execute("SELECT * FROM menu").fetchall()

    return jsonify([dict(food) for food in foods])


# Place order
@app.route("/api/orders", methods=["POST"])
def place_order():
    data = request.get_json(silent=True) or {}

    food_id = data.get("food_id")
    quantity = data.get("quantity")

    if type(quantity) is not int or quantity <= 0:
        return jsonify({"message": "Invalid quantity"}), 400

    with connect_db() as conn:

        food = conn.execute(
            "SELECT * FROM menu WHERE id = ?",
            (food_id,)
        ).fetchone()

        if not food:
            return jsonify({"message": "Food not found"}), 404

        total = food["price"] * quantity

        cursor = conn.execute(
            """INSERT INTO orders
            (food_id, quantity, total, status)
            VALUES (?, ?, ?, ?)""",
            (food_id, quantity, total, "Confirmed")
        )

        order_id = cursor.lastrowid

    return jsonify({
        "message": "Order placed successfully",
        "order_id": order_id,
        "total": total
    }), 201


# View orders
@app.route("/api/orders", methods=["GET"])
def orders():

    with connect_db() as conn:

        result = conn.execute("""
            SELECT orders.id, menu.name,
            orders.quantity, orders.total, orders.status
            FROM orders
            JOIN menu ON orders.food_id = menu.id
        """).fetchall()

    return jsonify([dict(order) for order in result])


# Health check
@app.route("/health")
def health():
    return jsonify({"status": "running"})


if __name__ == "__main__":
    app.run(port=5000, debug=False)