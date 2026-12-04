import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bulk_discount import BulkOrderDiscount
from main import App
from models import (Customer, InsufficientStockError, InvalidDiscountError, Order, Product, QuickDealError,
                    StandardDiscount, priority_for)
from repository import SqliteOrderRepository
from service import AccessDeniedError, QuickDealService

# Every test stores the value it really got here. make_test_report.py prints these in the report.
ACTUAL = {}


def record(test_id, value):
    ACTUAL[test_id] = value
    return value


def describe(error):
    """'ErrorType: message' for a caught exception."""
    return f"{type(error).__name__}: {error}"


class Base(unittest.TestCase):
    def setUp(self):
        self.repo = SqliteOrderRepository(":memory:")
        self.repo.initialise()
        self.service = QuickDealService(self.repo)
        self.addCleanup(self.repo.conn.close)

    def stock(self, code):
        return self.service.find_product(code)["stock_qty"]


class UnitTests(Base):
    def test_tc01_standard_discount(self):
        actual = record("TC01", f"{StandardDiscount(5).net_amount(134000):.2f}")
        self.assertEqual(actual, "127300.00")

    def test_tc02_bulk_applies(self):
        actual = record("TC02", f"{BulkOrderDiscount().net_amount(50000, 20):.2f}")
        self.assertEqual(actual, "49000.00")

    def test_tc03_bulk_not_applied(self):
        actual = record("TC03", f"{BulkOrderDiscount().net_amount(50000, 19):.2f}")
        self.assertEqual(actual, "50000.00")

    def test_tc04_invalid_discount(self):
        with self.assertRaises(InvalidDiscountError) as caught:
            StandardDiscount(35)
        record("TC04", describe(caught.exception))

    def test_tc05_reduce_stock(self):
        p = Product("P003", "Mechanical Keyboard", 3500, 120)
        p.reduce_stock(10)
        actual = record("TC05", str(p.stock))
        self.assertEqual(actual, "110")

    def test_tc06_insufficient_stock(self):
        p = Product("P001", "Laptop Pro 14", 65000, 40)
        with self.assertRaises(InsufficientStockError) as caught:
            p.reduce_stock(50)
        record("TC06", f"{describe(caught.exception)} | stock stays {p.stock}")
        self.assertEqual(p.stock, 40)

    def test_tc07_duplicate_item(self):
        order = Order(Customer("A", "a@x.example"))
        mouse = Product("P002", "Wireless Mouse", 800, 200)
        order.add_item(mouse, 2)
        with self.assertRaisesRegex(ValueError, "Duplicate product P002 in order") as caught:
            order.add_item(mouse, 1)
        record("TC07", describe(caught.exception))

    def test_tc08_rollback(self):
        o = self.service.place_order(1, {"P003": 3, "P001": 50}, 0, "CLERK")
        with self.assertRaises(InsufficientStockError):
            self.service.ship_order(o.order_id)
        record("TC08", f"P003 = {self.stock('P003')} (original 120), P001 = {self.stock('P001')}")
        self.assertEqual(self.stock("P003"), 120)

    def test_tc09_foreign_key(self):
        with self.assertRaises(QuickDealError) as caught:
            self.service.delete_customer(1)
        present = self.service.find_customer(1) is not None
        record("TC09", f"{describe(caught.exception)} | customer 1 still present: {present}")
        self.assertTrue(present)

    def test_tc10_priority(self):
        actual = record("TC10", f"{priority_for(99999.99)} and {priority_for(100000.00)}")
        self.assertEqual(actual, "Standard and High Value")

    def test_tc11_duplicate_email(self):
        with self.assertRaisesRegex(QuickDealError, "already exists") as caught:
            self.service.add_customer("Apex Trading", "IT", "Chennai", "accounts@apex.example")
        record("TC11", describe(caught.exception))

    def test_tc12_sql_injection(self):
        found = self.service.search_customers("' OR '1'='1")
        record("TC12", f"{len(found)} customers found")
        self.assertEqual(found, [])

    def test_tc13_salted_hash(self):
        self.service.create_user("a", "same", "CLERK")
        self.service.create_user("b", "same", "CLERK")
        hashes = [r[0] for r in self.repo.query("SELECT password_hash FROM users")]
        record("TC13", f"hashes differ: {hashes[0] != hashes[1]}, length {len(hashes[0])}")
        self.assertNotEqual(hashes[0], hashes[1])

    def test_tc14_manager_discount(self):
        net = self.service.place_order(1, {"P001": 1}, 20, "MANAGER").net()
        record("TC14", f"order created, net {net:.2f}")
        self.assertEqual(net, 52000)

    def test_tc15_only_manager_cancels_approved(self):
        order_id = self.service.place_order(1, {"P001": 1}, 0, "CLERK").order_id
        self.repo.update(order_id, "Approved")
        with self.assertRaises(AccessDeniedError) as caught:
            self.service.cancel_order(order_id, "Customer changed mind", "CLERK")
        self.service.cancel_order(order_id, "Customer changed mind", "MANAGER")
        status = self.repo.get(order_id)["status"]
        record("TC15", f"CLERK: {describe(caught.exception)} | MANAGER then cancelled it: {status}")
        self.assertEqual(status, "Cancelled")


class IntegrationTest(Base):
    def test_scenario_s1_to_s11(self):
        self.service.create_user("meera", "pw", "CLERK")
        inputs = iter(["meera", "meera", "7", "3", "2", "P003", "3", "P002", "4", "", "5",
                       "3", "1", "P001", "1", "", "20", "8", "nov", "4", "1002",
                       "3", "1", "P003", "3", "P001", "50", "", "0", "4", "1008",
                       "5", "1007", "", "Customer changed requirements", "9", "0"])
        secrets = iter(["wrong123", "pw"])
        out = []
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "report.json")
            App(self.service, lambda p: next(inputs), out.append, lambda p: next(secrets), path).run()
            with open(path) as f:
                report = json.load(f)
        text = "\n".join(out)
        for expected in ("Attempt 1 of 3", "Welcome, meera (CLERK)", "403550.00", "Net 13015.00",
                         "[DENIED]", "3 | Nova Healthcare", "P003: 120 -> 110",
                         "Stock unchanged: P003 = 110, P001 = 40", "Order 1007 cancelled."):
            self.assertIn(expected, text)
        stocks = (self.stock("P003"), self.stock("P002"), self.stock("P001"))
        statuses = [self.repo.get(i)["status"] for i in (1002, 1007, 1008)]
        record("IT01", f"stock P003/P002/P001 = {stocks[0]}/{stocks[1]}/{stocks[2]}; "
                       f"orders 1002/1007/1008 = {'/'.join(statuses)}; "
                       f"report: {report['orders_counted']} orders, total {report['total_net_value']:.2f}")
        self.assertEqual(stocks, (110, 190, 40))
        self.assertEqual(statuses, ["Shipped", "Cancelled", "Submitted"])
        self.assertEqual((report["orders_counted"], report["total_net_value"]), (6, 3664050))


if __name__ == "__main__":
    unittest.main()
