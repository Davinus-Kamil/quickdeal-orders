"""Bulk discount policy (developed on branch feature/discount-policy)."""
from models import StandardDiscount


class BulkOrderDiscount(StandardDiscount):
    def __init__(self, percent=0, min_qty=20, extra=2):
        super().__init__(percent)
        self.min_qty, self.extra = min_qty, extra

    def net_amount(self, gross, total_qty=0):
        percent = self.percent + (self.extra if total_qty >= self.min_qty else 0)
        return round(gross * (1 - percent / 100), 2)
