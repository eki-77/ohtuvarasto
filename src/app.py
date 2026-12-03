import math
import secrets

from flask import (
    Blueprint,
    Flask,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from varasto import Varasto

warehouse_routes = Blueprint("warehouse", __name__)


def _positive_number(field):
    try:
        number = float(request.form.get(field, ""))
    except ValueError:
        return None
    if not math.isfinite(number) or number <= 0:
        return None
    return number


def _find_warehouse(warehouse_id):
    warehouse = next(
        (
            item
            for item in current_app.config["WAREHOUSES"]
            if item["id"] == warehouse_id
        ),
        None,
    )
    if warehouse is None:
        abort(404)
    return warehouse


def _add_stock(warehouse, amount):
    stock = warehouse["stock"]
    before = stock.saldo
    stock.lisaa_varastoon(amount)
    changed = stock.saldo - before
    flash(f"Added {changed:g} to {warehouse['name']}.", "success")


def _withdraw_stock(warehouse, amount):
    changed = warehouse["stock"].ota_varastosta(amount)
    flash(f"Withdrew {changed:g} from {warehouse['name']}.", "success")


def _update_stock(warehouse):
    amount = _positive_number("amount")
    if amount is None:
        flash("Enter a positive, finite amount.", "error")
        return

    action = request.form.get("action")
    if action == "add":
        _add_stock(warehouse, amount)
    elif action == "withdraw":
        _withdraw_stock(warehouse, amount)
    else:
        flash("Choose whether to add or withdraw stock.", "error")


def _add_warehouse(name, capacity):
    warehouse_id = current_app.config["NEXT_WAREHOUSE_ID"]
    current_app.config["NEXT_WAREHOUSE_ID"] += 1
    current_app.config["WAREHOUSES"].append(
        {"id": warehouse_id, "name": name, "stock": Varasto(capacity)}
    )


@warehouse_routes.get("/")
def index():
    return render_template(
        "index.html", warehouses=current_app.config["WAREHOUSES"]
    )


@warehouse_routes.post("/warehouses")
def create_warehouse():
    name = request.form.get("name", "").strip()
    capacity = _positive_number("capacity")
    if not name or capacity is None:
        flash("Enter a name and a positive, finite warehouse size.", "error")
        return redirect(url_for("warehouse.index"))
    if any(item["name"] == name for item in current_app.config["WAREHOUSES"]):
        flash("A warehouse with that name already exists.", "error")
        return redirect(url_for("warehouse.index"))

    _add_warehouse(name, capacity)
    flash(f"Created warehouse {name}.", "success")
    return redirect(url_for("warehouse.index"))


@warehouse_routes.post("/warehouses/<int:warehouse_id>/stock")
def update_stock(warehouse_id):
    warehouse = _find_warehouse(warehouse_id)
    _update_stock(warehouse)
    return redirect(url_for("warehouse.index"))


def create_app():
    flask_app = Flask(__name__)
    flask_app.secret_key = secrets.token_hex(32)
    flask_app.config["WAREHOUSES"] = []
    flask_app.config["NEXT_WAREHOUSE_ID"] = 1
    flask_app.register_blueprint(warehouse_routes)
    return flask_app


app = create_app()


if __name__ == "__main__":
    app.run()
