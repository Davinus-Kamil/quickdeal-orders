# Test report

Generated: 2026-12-04 16:37 | Python 3.15.2 | SQLite 3.53.4 | Windows
Run: 16 tests, 0 failures, 0 errors. All tests use an in-memory SQLite database seeded from seed.sql.

| Test ID | Scenario | Input | Expected | Actual | Result |
|---|---|---|---|---|---|
| TC01 | Standard discount | Gross 134,000, 5 percent | 127300.00 | 127300.00 | PASS |
| TC02 | Bulk discount applies | 50,000 with quantity 20 | 49000.00 | 49000.00 | PASS |
| TC03 | Bulk discount does not apply | 50,000 with quantity 19 | 50000.00 | 50000.00 | PASS |
| TC04 | Invalid discount | 35 percent | InvalidDiscountError | InvalidDiscountError: Discount must be between 0 and 30 percent. | PASS |
| TC05 | Reduce stock | Stock 120, reduce 10 | 110 | 110 | PASS |
| TC06 | Insufficient stock | Stock 40, reduce 50 | InsufficientStockError, stock stays 40 | InsufficientStockError: Insufficient stock for Laptop Pro 14. Available: 40, Requested: 50 \| stock stays 40 | PASS |
| TC07 | Duplicate item in order | Add P002 twice | ValueError: Duplicate product P002 in order | ValueError: Duplicate product P002 in order | PASS |
| TC08 | Rollback on failed shipping | Order with P003 x 3 and P001 x 50 | P003 stays at its original stock (120) | P003 = 120 (original 120), P001 = 40 | PASS |
| TC09 | Foreign key protects customer | Delete customer 1 | Delete rejected, customer still present | QuickDealError: Customer has orders and cannot be deleted. \| customer 1 still present: True | PASS |
| TC10 | Priority label | Net 99,999.99 and 100,000.00 | Standard and High Value | Standard and High Value | PASS |
| TC11 | Duplicate customer email (extra) | Add customer with accounts@apex.example | Already exists, no row added | QuickDealError: A customer with this email already exists. | PASS |
| TC12 | SQL injection text (extra) | Search text ' OR '1'='1 | No customers found | 0 customers found | PASS |
| TC13 | Salted password hash (extra) | Same password for two users | Two different hashes | hashes differ: True, length 97 | PASS |
| TC14 | Manager gives 20 percent (extra) | MANAGER, customer 1, P001 x 1, 20 percent | Order created, net 52000.00 | order created, net 52000.00 | PASS |
| TC15 | Only MANAGER cancels Approved (extra) | Approved order, CLERK then MANAGER cancels | CLERK denied, MANAGER succeeds | CLERK: AccessDeniedError: Only a MANAGER can cancel an Approved order. \| MANAGER then cancelled it: Cancelled | PASS |
| IT01 | Integration: scenario S1 to S11 | Typed menu inputs S1 to S11 on a fresh database | Stock 110/190/40; orders Shipped/Cancelled/Submitted; 6 orders, total 3664050.00 | stock P003/P002/P001 = 110/190/40; orders 1002/1007/1008 = Shipped/Cancelled/Submitted; report: 6 orders, total 3664050.00 | PASS |

**Summary: 16 of 16 PASS.**
