"""B2: runs the 5 constraint tests on a fresh in-memory database and shows each error."""
from repository import SqliteOrderRepository

repo = SqliteOrderRepository()
repo.initialise()
print("PRAGMA foreign_keys =", repo.query("PRAGMA foreign_keys")[0][0], "(1 = ON)")
print("Tables:", ", ".join(r[0] for r in repo.query(
    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")))

TESTS = [
    ("1", "Product with unit_price = -5",
     "INSERT INTO products (product_code, name, unit_price) VALUES ('P900', 'Bad', -5)", "CHECK constraint failed"),
    ("2", "Second product with code P001",
     "INSERT INTO products (product_code, name, unit_price) VALUES ('P001', 'Copy', 5)",
     "UNIQUE constraint failed: products.product_code"),
    ("3", "Order for customer_id = 99",
     "INSERT INTO orders (customer_id, order_date) VALUES (99, '2026-12-01')", "FOREIGN KEY constraint failed"),
    ("4", "Order with discount_percent = 35",
     "INSERT INTO orders (customer_id, order_date, discount_percent) VALUES (1, '2026-12-01', 35)",
     "CHECK constraint failed"),
    ("5", "Second item for same order and product",
     "INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (1001, 1, 1, 65000)",
     "UNIQUE constraint failed: order_items.order_id, order_items.product_id"),
]
for num, title, sql, expected in TESTS:
    print(f"\nTest {num}: {title}\n  SQL     : {sql}\n  Expected: {expected}")
    try:
        repo.execute(sql)
        print("  Actual  : NO ERROR (constraint missing!)  -> FAIL")
    except Exception as e:
        print(f"  Actual  : {e}\n  Result  : {'PASS' if str(e).startswith(expected) else 'CHECK'}")
