# B3 Notes

## Q6 Category summary (output of sql_demo.py)
| category | products | avg_price | min_price | max_price | total_stock |
|---|---|---|---|---|---|
| Accessories | 4 | 3575.00 | 800.00 | 7500.00 | 490 |
| Computers | 1 | 65000.00 | 65000.00 | 65000.00 | 40 |
| Displays | 1 | 18000.00 | 18000.00 | 18000.00 | 60 |

## Q8 Index note
An index is a sorted lookup structure, like a book index: the database jumps to matching rows instead of scanning every row, so reads (WHERE, JOIN) are faster.
Every INSERT, UPDATE or DELETE must also update the index, so writes are slower and the index uses extra disk space.
In our plan, `SEARCH o USING INDEX idx_orders_customer (customer_id=?)` replaced `SEARCH o USING AUTOMATIC PARTIAL COVERING INDEX` (SQLite had to build a temporary index on the fly).
