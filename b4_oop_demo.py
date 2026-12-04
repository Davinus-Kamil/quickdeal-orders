"""B4 demo: runs every sample input from the B4 table and prints Expected vs Actual.
Run with:  py -c "import b4_oop_demo"   (it runs when imported)."""
from bulk_discount import BulkOrderDiscount
from models import (Customer, DiscountPolicy, InsufficientStockError, InvalidDiscountError, Order,
                    OrderItem, OrderStateError, Product, QuickDealError, StandardDiscount)
from repository import Repository, SqliteOrderRepository

results = []


def check(label, expected, action):
    """Run action(); compare its result (or the exception it raises) with expected."""
    try:
        actual = action()
    except Exception as e:                      # we WANT to see the exception text
        actual = f"{type(e).__name__}: {e}"
    if " " not in expected and ":" not in expected:   # expected is only an exception type name
        ok = actual.startswith(expected)
    else:
        ok = actual == expected
    results.append(ok)
    print(f"\n{label}\n  Expected: {expected}\n  Actual  : {actual}\n  Result  : {'PASS' if ok else 'FAIL'}")


apex = Customer("Apex Solutions", "accounts@apex.example", "IT Services", "Chennai")
laptop = Product("P001", "Laptop Pro 14", 65000, 40)
mouse = Product("P002", "Wireless Mouse", 800, 200)

print("=== Sample inputs from the PDF (B4 table) ===")
o = Order(apex, StandardDiscount(5))
o.add_item(laptop, 2)
o.add_item(mouse, 5)
check("o.gross(), o.net(), o.priority()", "134000.00, 127300.00, High Value",
      lambda: f"{o.gross():.2f}, {o.net():.2f}, {o.priority()}")
check("o.add_item(mouse, 1)", "ValueError: Duplicate product P002 in order", lambda: o.add_item(mouse, 1))
check("StandardDiscount(35)", "InvalidDiscountError: Discount must be between 0 and 30 percent.",
      lambda: StandardDiscount(35))
check("BulkOrderDiscount().net_amount(50000, 20)", "49000.00", lambda: f"{BulkOrderDiscount().net_amount(50000, 20):.2f}")
check("BulkOrderDiscount().net_amount(50000, 19)", "50000.00", lambda: f"{BulkOrderDiscount().net_amount(50000, 19):.2f}")
check("Polymorphism loop: [StandardDiscount(10), BulkOrderDiscount(5)] with net_amount(100000, 25)",
      "90000.00 and 93000.00",
      lambda: " and ".join(f"{p.net_amount(100000, 25):.2f}" for p in [StandardDiscount(10), BulkOrderDiscount(5)]))
check("laptop.reduce_stock(50) when stock is 40",
      "InsufficientStockError: Insufficient stock for Laptop Pro 14. Available: 40, Requested: 50",
      lambda: laptop.reduce_stock(50))

print("\n=== Extra proofs for the viva (one per OOP concept) ===")
check("Abstraction: DiscountPolicy() cannot be created", "TypeError", lambda: DiscountPolicy())
check("Abstraction: Repository() cannot be created", "TypeError", lambda: Repository())
check("Inheritance: BulkOrderDiscount is a StandardDiscount", "True",
      lambda: str(isinstance(BulkOrderDiscount(), StandardDiscount)))
check("Encapsulation: laptop.stock = 5 is blocked (read-only property)", "AttributeError",
      lambda: setattr(laptop, "stock", 5))
check("Encapsulation: stock after the failed attempt is still 40", "40", lambda: str(laptop.stock))
check("Encapsulation: private name is mangled to _Product__stock", "40", lambda: str(laptop._Product__stock))
check("Constructor validation: Customer with email 'abc'", "ValueError: Email must contain @",
      lambda: Customer("X", "abc"))
check("Constructor validation: OrderItem quantity 0", "ValueError: Quantity must be greater than zero",
      lambda: OrderItem(mouse, 0))
check("Default argument (overloading style): OrderItem(mouse) has quantity 1", "1", lambda: str(OrderItem(mouse).quantity))
check("Composition: an Order holds its items in a dict keyed by product code", "['P001', 'P002']",
      lambda: str(list(o.items)))
check("__str__ of an order", "Order None | Apex Solutions | Draft | Net 127300.00", lambda: str(o))
check("Exception hierarchy: all three inherit QuickDealError", "True",
      lambda: str(all(issubclass(e, QuickDealError)
                      for e in (InsufficientStockError, InvalidDiscountError, OrderStateError))))
check("Interface: SqliteOrderRepository implements Repository", "True",
      lambda: str(isinstance(SqliteOrderRepository(), Repository)))

print(f"\nSummary: {sum(results)} of {len(results)} checks PASS")
