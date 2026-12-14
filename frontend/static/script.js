// Display food items
async function loadMenu() {

    const response = await fetch("/api/menu");
    const foods = await response.json();

    const menu = document.getElementById("menu");
    menu.replaceChildren();

    foods.forEach(food => {

        const card = document.createElement("div");
        card.className = "card";

        const title = document.createElement("h3");
        title.textContent = food.name;

        const price = document.createElement("p");
        price.textContent = `₹${food.price}`;

        const button = document.createElement("button");
        button.textContent = "Order Now";
        button.onclick = () => placeOrder(food.id);

        card.append(title, price, button);
        menu.append(card);

    });
}


// Place order
async function placeOrder(id) {

    const response = await fetch("/api/orders", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            food_id: id,
            quantity: 1
        })
    });

    const result = await response.json();

    alert(result.message);

    if (response.ok) {
        loadOrders();
    }
}


// Display orders
async function loadOrders() {

    const response = await fetch("/api/orders");
    const orders = await response.json();

    const container = document.getElementById("orders");
    container.replaceChildren();

    orders.forEach(order => {

        const row = document.createElement("p");

        row.textContent =
            `Order #${order.id} - ${order.name} - ` +
            `₹${order.total} - ${order.status}`;

        container.append(row);

    });
}


loadMenu();
loadOrders();