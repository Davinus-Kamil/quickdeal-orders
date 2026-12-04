# B2 Normalisation

**Flat sheet:** order, date, customer, city, items(product:qty), product names, category, price, disc.

## UNF problem
`items`, `product names`, `category`, `price` hold several values in one cell.

## 1NF - one value per cell, one row per order line
| order | date | customer | city | disc | product_code | product_name | category | price | qty |
|---|---|---|---|---|---|---|---|---|---|
| 1001 | 2026-11-03 | Apex Solutions | Chennai | 5 | P001 | Laptop Pro 14 | Computers | 65000 | 2 |
| 1001 | 2026-11-03 | Apex Solutions | Chennai | 5 | P002 | Wireless Mouse | Accessories | 800 | 5 |
| 1002 | 2026-11-05 | BrightEdge Retail | Bengaluru | 0 | P003 | Mechanical Keyboard | Accessories | 3500 | 10 |
| 1002 | 2026-11-05 | BrightEdge Retail | Bengaluru | 0 | P002 | Wireless Mouse | Accessories | 800 | 10 |

Key = (order, product_code).

## 2NF - remove partial dependencies
Order/customer details depend only on `order`; product details only on `product_code`; `qty` depends on both.
- orders(**order_id**, date, customer, city, disc)
- products(**product_code**, name, category, price)
- order_items(**order_id, product_code**, qty)

## 3NF - remove transitive dependencies
`city` depends on the customer, `category` depends on the product.
- customers(**customer_id**, name, industry, city, email)
- categories(**category_id**, category_name)
- products(**product_id**, product_code, name, *category_id*, unit_price, stock_qty)
- orders(**order_id**, *customer_id*, order_date, status, discount_percent, cancel_reason)
- order_items(**item_id**, *order_id*, *product_id*, quantity, unit_price)

(users(user_id, username, password_hash, role) is added for login.) Bold = primary key, italic = foreign key.

## DDL / DML / DQL / DCL / TCL
| Statement | Category | Statement | Category | Statement | Category |
|---|---|---|---|---|---|
| CREATE TABLE | DDL | SELECT | DQL | COMMIT | TCL |
| INSERT | DML | GRANT | DCL | ROLLBACK | TCL |
| ALTER TABLE | DDL | UPDATE | DML | DROP TABLE | DDL |
| REVOKE | DCL | DELETE | DML | | |
