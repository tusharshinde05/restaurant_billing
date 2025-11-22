# app.py
import json
from flask import Flask, render_template, request, redirect, url_for, session
from datetime import datetime
from menu_data import MENU, TAX_PERCENT, SERVICE_CHARGE
from models import db, Order

app = Flask(__name__)

# AWS RDS DATABASE URI
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "postgresql://postgres:tushar55@billing-db.cxk8y8sa09en.eu-north-1.rds.amazonaws.com:5432/billingdb"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = "change_this_secret_key"  # update later for security

db.init_app(app)


def calculate_totals(order_items):
    subtotal = sum(item["total"] for item in order_items)
    tax = subtotal * (TAX_PERCENT / 100.0)
    grand_total = subtotal + tax + SERVICE_CHARGE
    return subtotal, tax, grand_total


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        table_no = request.form.get("table_no", "").strip()
        customer_name = request.form.get("customer_name", "").strip()

        session["table_no"] = table_no if table_no else None
        session["customer_name"] = customer_name if customer_name else None
        session["order_items"] = []

        return redirect(url_for("order"))

    return render_template("index.html")


@app.route("/order", methods=["GET", "POST"])
def order():
    if "order_items" not in session:
        session["order_items"] = []

    order_items = session.get("order_items", [])

    if request.method == "POST":
        action = request.form.get("action")

        if action == "add_item":
            try:
                item_id = int(request.form.get("item_id"))
                qty = int(request.form.get("qty"))

                if item_id not in MENU or qty <= 0:
                    raise ValueError("Invalid item or quantity")

                item_data = MENU[item_id]
                total_price = item_data["price"] * qty

                order_items.append(
                    {
                        "id": item_id,
                        "name": item_data["name"],
                        "price": item_data["price"],
                        "qty": qty,
                        "total": total_price,
                    }
                )
                session["order_items"] = order_items

            except (TypeError, ValueError):
                pass

        elif action == "remove_item":
            try:
                index = int(request.form.get("index"))
                if 0 <= index < len(order_items):
                    order_items.pop(index)
                    session["order_items"] = order_items
            except:
                pass

        elif action == "clear_order":
            session["order_items"] = []

        elif action == "finish" and order_items:
            return redirect(url_for("invoice"))

    subtotal, tax, grand_total = calculate_totals(order_items)

    return render_template(
        "order.html",
        menu=MENU,
        order_items=order_items,
        subtotal=subtotal,
        tax=tax,
        service_charge=SERVICE_CHARGE,
        tax_percent=TAX_PERCENT,
        grand_total=grand_total,
        table_no=session.get("table_no"),
        customer_name=session.get("customer_name"),
    )


@app.route("/invoice")
def invoice():
    order_items = session.get("order_items", [])
    subtotal, tax, grand_total = calculate_totals(order_items)

    return render_template(
        "invoice.html",
        order_items=order_items,
        subtotal=subtotal,
        tax=tax,
        service_charge=SERVICE_CHARGE,
        grand_total=grand_total,
        datetime_str=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

@app.route("/save_invoice", methods=["POST"])
def save_invoice():
    order_items = session.get("order_items", [])
    subtotal, tax, grand_total = calculate_totals(order_items)

    order = Order(
        items=json.dumps(order_items),
        subtotal=subtotal,
        tax=tax,
        service_charge=SERVICE_CHARGE,
        grand_total=grand_total
    )
    db.session.add(order)
    db.session.commit()

    return {"status": "success"}

@app.route("/reset")
def reset():
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5000, debug=True)
