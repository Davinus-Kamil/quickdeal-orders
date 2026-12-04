"""Business classes and custom exceptions."""
from abc import ABC, abstractmethod


class QuickDealError(Exception):
    """Base class for expected application errors."""


class InsufficientStockError(QuickDealError):
    pass


class InvalidDiscountError(QuickDealError):
    pass


class OrderStateError(QuickDealError):
    pass


class DiscountPolicy(ABC):
    @abstractmethod
    def net_amount(self, gross, total_qty):
        """Return the amount after discount."""


class StandardDiscount(DiscountPolicy):
    def __init__(self, percent=0):
        if not 0 <= percent <= 30:
            raise InvalidDiscountError("Discount must be between 0 and 30 percent.")
        self.percent = percent

    def net_amount(self, gross, total_qty=0):
        return round(gross * (1 - self.percent / 100), 2)


class Product:
    def __init__(self, code, name, unit_price, stock):
        if unit_price <= 0 or stock < 0:
            raise ValueError("Price must be positive and stock cannot be negative")
        self.code, self.name, self.unit_price = code, name, unit_price
        self.__stock = stock

    @property
    def stock(self):
        return self.__stock

    def reduce_stock(self, qty):
        if qty > self.__stock:
            raise InsufficientStockError(
                f"Insufficient stock for {self.name}. Available: {self.__stock}, Requested: {qty}")
        self.__stock -= qty


class Customer:
    def __init__(self, name, email, industry="", city="", customer_id=None):
        if not name.strip():
            raise ValueError("Name is required")
        if "@" not in email:
            raise ValueError("Email must contain @")
        self.name, self.email = name, email
        self.industry, self.city, self.customer_id = industry, city, customer_id


class OrderItem:
    def __init__(self, product, quantity=1, unit_price=None):
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")
        self.product, self.quantity = product, quantity
        self.unit_price = product.unit_price if unit_price is None else unit_price

    def line_total(self):
        return self.quantity * self.unit_price


class Order:
    def __init__(self, customer, policy=None, status="Draft", order_id=None):
        self.customer = customer
        self.policy = policy or StandardDiscount(0)
        self.status, self.order_id = status, order_id
        self.items = {}

    def add_item(self, product, qty=1, unit_price=None):
        if product.code in self.items:
            raise ValueError(f"Duplicate product {product.code} in order")
        self.items[product.code] = OrderItem(product, qty, unit_price)

    def gross(self):
        return round(sum(i.line_total() for i in self.items.values()), 2)

    def net(self):
        qty = sum(i.quantity for i in self.items.values())
        return self.policy.net_amount(self.gross(), qty)

    def priority(self):
        return priority_for(self.net())

    def __str__(self):
        return f"Order {self.order_id} | {self.customer.name} | {self.status} | Net {self.net():.2f}"


def priority_for(net):
    return "High Value" if net >= 100000 else "Standard"
