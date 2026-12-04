"""B6 demo: the five sample cases from the B6 table, on a fresh in-memory database.
Run with:  py -c "import b6_demo"   (it runs when imported).
Log lines go to a temporary file and are printed at the end, so your real app.log is not touched."""
import logging
import os
import tempfile

from main import setup_logging
from models import QuickDealError
from repository import SqliteOrderRepository
from service import QuickDealService

LOG = os.path.join(tempfile.mkdtemp(), "b6_demo.log")
setup_logging(LOG)
repo = SqliteOrderRepository()
repo.initialise()
service = QuickDealService(repo)


def stock(code):
    return service.find_product(code)["stock_qty"]


def attempt(action):
    """Run action(); return 'ErrorType: message' if it raises, else None."""
    try:
        action()
    except Exception as e:
        return f"{type(e).__name__}: {e}"
    return None


def show(title, expected, actual):
    print(f"\n{title}\n  Expected: {expected}\n  Actual  : {actual}\n  Result  : {'PASS' if expected == actual else 'FAIL'}")


print("=== B6 case 1: shipping fails half-way and rolls back (S9 idea) ===")
order = service.place_order(1, {"P003": 3, "P001": 50}, 0, "CLERK")      # P003 is processed first, then P001 fails
print(f"Order {order.order_id} has items in this order: {list(order.items)} | before: P003 = {stock('P003')}, P001 = {stock('P001')}")
err = attempt(lambda: service.ship_order(order.order_id))
show("Ship order", "InsufficientStockError: Insufficient stock for Laptop Pro 14. Available: 40, Requested: 50", err)
show("After rollback (P003 was reduced inside the transaction, then undone)", "P003 = 120, P001 = 40",
     f"P003 = {stock('P003')}, P001 = {stock('P001')}")
show("Order status after the failed ship", "Submitted", repo.get(order.order_id)["status"])

print("\n=== B6 case 2: raise Accessories prices 10 percent, then ROLLBACK ===")
PRICES = "SELECT name, printf('%.2f', unit_price) FROM products WHERE category_id = 2 ORDER BY product_id"
fmt = lambda: ", ".join(f"{r[0]} {r[1]}" for r in repo.query(PRICES))
repo.execute("BEGIN")
repo.execute("UPDATE products SET unit_price = ROUND(unit_price * 1.1, 2) WHERE category_id = 2")
show("Inside the transaction", "Wireless Mouse 880.00, Mechanical Keyboard 3850.00, USB-C Dock 8250.00, HD Webcam 2750.00", fmt())
repo.execute("ROLLBACK")
show("After ROLLBACK", "Wireless Mouse 800.00, Mechanical Keyboard 3500.00, USB-C Dock 7500.00, HD Webcam 2500.00", fmt())

print("\n=== B6 case 3: delete customer 1 (Apex Solutions, who has orders) ===")
err = attempt(lambda: service.delete_customer(1))
show("Delete customer 1", "QuickDealError: Customer has orders and cannot be deleted.", err)
show("Customer 1 still present", "Apex Solutions", service.find_customer(1)["name"])

print("\n=== B6 case 4: add customer Apex Trading with an existing email ===")
before = len(repo.query("SELECT 1 FROM customers"))
err = attempt(lambda: service.add_customer("Apex Trading", "IT Services", "Chennai", "accounts@apex.example"))
show("Add customer", "QuickDealError: A customer with this email already exists.", err)
show("No row added (customer count)", str(before), str(len(repo.query("SELECT 1 FROM customers"))))

print("\n=== B6 case 5: ship order 1002 a second time ===")
service.ship_order(1002)
err = attempt(lambda: service.ship_order(1002))
show("Ship order 1002 again", "OrderStateError: Order 1002 is already Shipped.", err)

logging.shutdown()
print("\n=== Log lines written during this demo ===")
with open(LOG) as f:
    print(f.read())
