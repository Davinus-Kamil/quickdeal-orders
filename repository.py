"""Data access. Every statement is parameterised."""
import sqlite3
from abc import ABC, abstractmethod
from contextlib import contextmanager
from pathlib import Path

BASE = Path(__file__).parent


class Repository(ABC):
    @abstractmethod
    def add(self, customer_id, order_date, discount, items): ...
    @abstractmethod
    def get(self, order_id): ...
    @abstractmethod
    def update(self, order_id, status, reason=None): ...
    @abstractmethod
    def delete(self, order_id): ...


class SqliteOrderRepository(Repository):
    def __init__(self, path=":memory:"):
        self.conn = sqlite3.connect(path, isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

    def initialise(self):
        for name in ("schema.sql", "seed.sql"):
            self.conn.executescript((BASE / name).read_text())

    @contextmanager
    def transaction(self):
        self.conn.execute("BEGIN")
        try:
            yield
        except BaseException:
            self.conn.execute("ROLLBACK")
            raise
        self.conn.execute("COMMIT")

    def query(self, sql, params=()):
        return self.conn.execute(sql, params).fetchall()

    def execute(self, sql, params=()):
        return self.conn.execute(sql, params)

    def add(self, customer_id, order_date, discount, items):
        with self.transaction():
            order_id = self.execute(
                "INSERT INTO orders (customer_id, order_date, status, discount_percent) VALUES (?,?,?,?)",
                (customer_id, order_date, "Submitted", discount)).lastrowid
            for product_id, qty, price in items:
                self.execute("INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (?,?,?,?)",
                             (order_id, product_id, qty, price))
        return order_id

    def get(self, order_id):
        rows = self.query("SELECT * FROM orders WHERE order_id = ?", (order_id,))
        return rows[0] if rows else None

    def items(self, order_id):
        return self.query("SELECT i.*, p.product_code, p.name, p.stock_qty FROM order_items i "
                          "JOIN products p ON p.product_id = i.product_id WHERE i.order_id = ? ORDER BY i.item_id",
                          (order_id,))

    def update(self, order_id, status, reason=None):
        self.execute("UPDATE orders SET status = ?, cancel_reason = ? WHERE order_id = ?", (status, reason, order_id))

    def delete(self, order_id):
        with self.transaction():
            self.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
            self.execute("DELETE FROM orders WHERE order_id = ?", (order_id,))
