"""Business operations."""
import hashlib
import hmac
import json
import logging
import os
import sqlite3
from datetime import date

from models import (Customer, Order, OrderStateError, Product, QuickDealError, StandardDiscount, priority_for)

log = logging.getLogger("quickdeal")


class AccessDeniedError(QuickDealError):
    pass


def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + "$" + digest.hex()


class QuickDealService:
    def __init__(self, repo):
        self.repo = repo

    def create_user(self, username, password, role):
        self.repo.execute("INSERT INTO users (username, password_hash, role) VALUES (?,?,?)",
                          (username, hash_password(password), role))

    def login(self, username, password):
        rows = self.repo.query("SELECT * FROM users WHERE username = ?", (username,))
        if rows:
            salt = bytes.fromhex(rows[0]["password_hash"].split("$")[0])
            if hmac.compare_digest(hash_password(password, salt), rows[0]["password_hash"]):
                return rows[0]["role"]
        log.warning("Failed login for %s", username)
        return None

    def add_customer(self, name, industry, city, email):
        c = Customer(name, email, industry, city)
        try:
            new_id = self.repo.execute("INSERT INTO customers (name, industry, city, email) VALUES (?,?,?,?)",
                                       (c.name, c.industry, c.city, c.email)).lastrowid
        except sqlite3.IntegrityError as e:
            log.error("Add customer failed: %s", e)
            raise QuickDealError("A customer with this email already exists.") from e
        log.info("Customer %s created", new_id)
        return new_id

    def delete_customer(self, customer_id):
        try:
            return self.repo.execute("DELETE FROM customers WHERE customer_id = ?", (customer_id,)).rowcount
        except sqlite3.IntegrityError as e:
            log.error("Delete customer %s failed: %s", customer_id, e)
            raise QuickDealError("Customer has orders and cannot be deleted.") from e

    def add_product(self, code, name, category, price, stock):
        Product(code, name, price, stock)
        rows = self.repo.query("SELECT category_id FROM categories WHERE category_name = ?", (category,))
        if not rows:
            raise QuickDealError("Unknown category.")
        try:
            self.repo.execute("INSERT INTO products (product_code, name, category_id, unit_price, stock_qty) "
                              "VALUES (?,?,?,?,?)", (code, name, rows[0][0], price, stock))
        except sqlite3.IntegrityError as e:
            log.error("Add product failed: %s", e)
            raise QuickDealError("A product with this code already exists.") from e
        log.info("Product %s created", code)

    def find_product(self, code):
        rows = self.repo.query("SELECT * FROM products WHERE product_code = ?", (code,))
        return rows[0] if rows else None

    def find_customer(self, customer_id):
        rows = self.repo.query("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
        return rows[0] if rows else None

    def search_customers(self, text):
        return self.repo.query("SELECT * FROM customers WHERE name LIKE ? ORDER BY customer_id", (f"%{text}%",))

    def place_order(self, customer_id, cart, discount, role):
        row = self.find_customer(customer_id)
        if not row:
            raise QuickDealError("Customer not found.")
        if not cart:
            raise QuickDealError("An order needs at least one item.")
        policy = StandardDiscount(discount)
        if discount > 10 and role != "MANAGER":
            log.warning("Discount %.2f%% denied for role %s", discount, role)
            raise AccessDeniedError("Discounts above 10% need a MANAGER login. Order not created.")
        order = Order(Customer(row["name"], row["email"]), policy, "Submitted")
        lines = []
        for code, qty in cart.items():
            p = self.find_product(code)
            if not p:
                raise QuickDealError(f"Unknown product {code}.")
            order.add_item(Product(code, p["name"], p["unit_price"], p["stock_qty"]), qty)
            lines.append((p["product_id"], qty, p["unit_price"]))
        order.order_id = self.repo.add(customer_id, date.today().isoformat(), discount, lines)
        log.info("Order %s created for customer %s, net %.2f", order.order_id, customer_id, order.net())
        return order

    def load_order(self, order_id):
        row = self.repo.get(order_id)
        if not row:
            raise OrderStateError(f"Order {order_id} not found.")
        c = self.find_customer(row["customer_id"])
        order = Order(Customer(c["name"], c["email"]), StandardDiscount(row["discount_percent"]),
                      row["status"], order_id)
        for i in self.repo.items(order_id):
            order.add_item(Product(i["product_code"], i["name"], i["unit_price"], i["stock_qty"]),
                           i["quantity"], i["unit_price"])
        return order

    def ship_order(self, order_id):
        """All-or-nothing. Returns [(code, before, after)]."""
        changes = []
        try:
            with self.repo.transaction():
                order = self.load_order(order_id)
                if order.status == "Shipped":
                    raise OrderStateError(f"Order {order_id} is already Shipped.")
                if order.status not in ("Submitted", "Approved"):
                    raise OrderStateError(f"Order {order_id} is {order.status} and cannot be shipped.")
                for code, item in order.items.items():
                    before = item.product.stock
                    item.product.reduce_stock(item.quantity)
                    self.repo.execute("UPDATE products SET stock_qty = ? WHERE product_code = ?",
                                      (item.product.stock, code))
                    changes.append((code, before, item.product.stock))
                self.repo.update(order_id, "Shipped")
        except QuickDealError as e:
            log.error("Ship order %s failed: %s", order_id, e)
            log.info("Transaction rolled back for order %s", order_id)
            raise
        log.info("Order %s shipped", order_id)
        return changes

    def cancel_order(self, order_id, reason, role):
        order = self.load_order(order_id)
        if order.status in ("Shipped", "Cancelled"):
            raise OrderStateError(f"Order {order_id} is {order.status} and cannot be cancelled.")
        if order.status == "Approved" and role != "MANAGER":
            log.warning("Cancel of approved order %s denied for role %s", order_id, role)
            raise AccessDeniedError("Only a MANAGER can cancel an Approved order.")
        if not reason.strip():
            raise QuickDealError("A cancellation reason is required.")
        self.repo.update(order_id, "Cancelled", reason.strip())
        log.info("Order %s cancelled", order_id)

    def active_orders(self):
        ids = self.repo.query("SELECT order_id FROM orders WHERE status <> ? ORDER BY order_id", ("Cancelled",))
        return [self.load_order(r[0]) for r in ids]

    def report(self):
        orders = self.active_orders()
        by_priority = {"High Value": 0, "Standard": 0}
        totals = {}
        for o in orders:
            by_priority[priority_for(o.net())] += 1
            totals[o.customer.name] = totals.get(o.customer.name, 0) + o.net()
        top = sorted(totals.items(), key=lambda pair: -pair[1])[:3]
        return {"generated_on": date.today().isoformat(), "orders_counted": len(orders),
                "total_net_value": round(sum(o.net() for o in orders), 2), "by_priority": by_priority,
                "top_customers": [{"customer": n, "net_value": round(v, 2)} for n, v in top]}

    def export_report(self, path="report.json"):
        with open(path, "w") as f:
            json.dump(self.report(), f, indent=2)
        log.info("Report written to %s", path)
