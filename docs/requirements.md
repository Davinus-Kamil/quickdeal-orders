# B1 Requirements

**Scope:** a command-line system for QuickDeal Electronics to manage customers, products, orders and stock. Out of scope: web UI, payments, multi-warehouse.

**Users:** Clerk (enters orders, discount up to 10%) and Manager (any discount up to 30%, can cancel Approved orders).

## Functional requirements
| ID | Requirement |
|---|---|
| FR1 | Users log in with username/password (3 attempts). |
| FR2 | Add and search customers (unique email). |
| FR3 | Add products with category, price and stock. |
| FR4 | Place an order for one customer with one or more items; a product appears once per order. |
| FR5 | Gross = sum(qty x price); net = gross x (1 - discount/100); discount 0-30%. |
| FR6 | Label orders High Value (net >= 100,000) or Standard. |
| FR7 | Clerk discount max 10%; above 10% needs Manager. |
| FR8 | Ship an order: stock reduces only on shipping, all-or-nothing. |
| FR9 | Cancel an order with a mandatory reason; Shipped orders cannot be cancelled; Approved needs Manager. |
| FR10 | Report total net value, order counts by priority, top 3 customers (cancelled excluded). |
| FR11 | Export the report to report.json. |
| FR12 | Log INFO/WARN/ERROR events to app.log. |

## Non-functional requirements
- **Reliability:** transactions with rollback; foreign keys and CHECK constraints stop bad data.
- **Security:** salted password hashes; parameterised SQL only; role-based access control.
- **Performance:** index on orders(customer_id); all expected operations finish instantly for this data size.
