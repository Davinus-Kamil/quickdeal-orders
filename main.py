"""Menu (presentation layer)."""
import logging
from getpass import getpass
from pathlib import Path

from models import QuickDealError
from repository import SqliteOrderRepository
from service import AccessDeniedError, QuickDealService

DB = Path(__file__).parent / "quickdeal.db"
MENU = ("\n1 Add customer  2 Add product  3 Place order  4 Ship order  5 Cancel order\n"
        "6 View order    7 Reports      8 Search customer  9 Export report  0 Exit")


def setup_logging(path="app.log"):
    logging.addLevelName(logging.WARNING, "WARN")
    logging.basicConfig(filename=path, level=logging.INFO, datefmt="%Y-%m-%d %H:%M:%S",
                        format="%(asctime)s | %(levelname)s | %(message)s")


class App:
    def __init__(self, service, ask=input, say=print, ask_secret=getpass, report_path="report.json"):
        self.service, self.ask, self.say = service, ask, say
        self.ask_secret, self.report_path = ask_secret, report_path
        self.role = None

    def ask_text(self, prompt):
        while True:
            value = self.ask(prompt).strip()
            if value:
                return value
            self.say("This value is required.")

    def ask_number(self, prompt, kind=int, minimum=0):
        while True:
            try:
                value = kind(self.ask(prompt).strip())
                if value >= minimum:
                    return value
            except ValueError:
                pass
            self.say(f"Please enter a valid number (at least {minimum}).")

    def login(self):
        for attempt in range(1, 4):
            name = self.ask("Username: ").strip()
            self.role = self.service.login(name, self.ask_secret("Password: "))
            if self.role:
                self.say(f"Welcome, {name} ({self.role})")
                return True
            self.say(f"Invalid username or password. (Attempt {attempt} of 3)")
        return False

    def add_customer(self):
        name, industry = self.ask_text("Name: "), self.ask_text("Industry: ")
        city, email = self.ask_text("City: "), self.ask_text("Email: ")
        self.say(f"Customer {self.service.add_customer(name, industry, city, email)} added.")

    def add_product(self):
        code, name = self.ask_text("Product code: ").upper(), self.ask_text("Name: ")
        category = self.ask_text("Category: ")
        price = self.ask_number("Unit price: ", float, 0.01)
        self.service.add_product(code, name, category, price, self.ask_number("Stock: "))
        self.say("Product added.")

    def place_order(self):
        customer_id = self.ask_number("Customer ID: ", int, 1)
        if not self.service.find_customer(customer_id):
            self.say("Customer not found.")
            return
        cart, seen = {}, set()
        while True:
            code = self.ask("Product code (blank to finish): ").strip().upper()
            if not code:
                break
            if code in seen:
                self.say(f"Duplicate product {code} in order")
            elif not self.service.find_product(code):
                self.say(f"Unknown product {code}.")
            else:
                cart[code] = self.ask_number("Quantity: ", int, 1)
                seen.add(code)
        o = self.service.place_order(customer_id, cart, self.ask_number("Discount %: ", float), self.role)
        self.say(f"Order {o.order_id} created for {o.customer.name}\n"
                 f"Gross {o.gross():.2f} | Discount {o.policy.percent:.2f}%\n"
                 f"Net {o.net():.2f} | {o.priority()} | {o.status}")

    def ship_order(self):
        order_id = self.ask_number("Order ID: ", int, 1)
        try:
            changes = self.service.ship_order(order_id)
        except QuickDealError as e:
            self.say(f"[ERROR] {e}")
            row = self.service.repo.get(order_id)
            if row:
                stock = ", ".join(f"{i['product_code']} = {i['stock_qty']}" for i in self.service.repo.items(order_id))
                self.say(f"Transaction rolled back.\nOrder {order_id} remains {row['status']}.\nStock unchanged: {stock}")
            return
        self.say(f"Order {order_id} shipped.\nStock updated:")
        for code, before, after in changes:
            self.say(f" {code}: {before} -> {after}")

    def cancel_order(self):
        order_id = self.ask_number("Order ID: ", int, 1)
        self.service.load_order(order_id)
        reason = self.ask("Reason: ").strip()
        while not reason:
            self.say("A cancellation reason is required.")
            reason = self.ask("Reason: ").strip()
        self.service.cancel_order(order_id, reason, self.role)
        self.say(f"Order {order_id} cancelled.")

    def view_order(self):
        o = self.service.load_order(self.ask_number("Order ID: ", int, 1))
        self.say(str(o))
        for code, i in o.items.items():
            self.say(f" {code} {i.product.name} x {i.quantity} = {i.line_total():.2f}")

    def reports(self):
        r = self.service.report()
        self.say(f"Total net value (excl. cancelled): {r['total_net_value']:.2f}\n"
                 f"Orders counted: {r['orders_counted']}\n"
                 f"High Value: {r['by_priority']['High Value']} | Standard: {r['by_priority']['Standard']}")
        rows = [(c["customer"], c["net_value"]) for c in r["top_customers"]]
        for name, value in rows:
            self.say(f" {name}: {value:.2f}")

    def search(self):
        found = self.service.search_customers(self.ask("Search text: ").strip())
        if not found:
            self.say("No customers found.")
        for c in found:
            self.say(f"{c['customer_id']} | {c['name']} | {c['industry']} | {c['city']}")

    def export(self):
        self.service.export_report(self.report_path)
        self.say("report.json written")

    def run(self):
        if not self.login():
            return
        actions = {"1": self.add_customer, "2": self.add_product, "3": self.place_order, "4": self.ship_order,
                   "5": self.cancel_order, "6": self.view_order, "7": self.reports, "8": self.search,
                   "9": self.export}
        while True:
            self.say(MENU)
            choice = self.ask("Choice: ").strip()
            if choice == "0":
                return
            try:
                actions.get(choice, lambda: self.say("Unknown choice."))()
            except AccessDeniedError as e:
                self.say(f"[DENIED] {e}")
            except (QuickDealError, ValueError) as e:
                self.say(f"[ERROR] {e}")


def main():
    setup_logging()
    new = not DB.exists()
    repo = SqliteOrderRepository(str(DB))
    service = QuickDealService(repo)
    if new:
        repo.initialise()
    for name, role in (("meera", "CLERK"), ("karthik", "MANAGER")):
        if not repo.query("SELECT 1 FROM users WHERE username = ?", (name,)):
            service.create_user(name, getpass(f"First run: set a password for {name}: "), role)
    App(service).run()


if __name__ == "__main__":
    main()
