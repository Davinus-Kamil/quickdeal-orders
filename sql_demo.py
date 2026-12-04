"""Prints B2 constraint tests, B3 queries and the B6 price rollback on a fresh in-memory database."""
from repository import SqliteOrderRepository

repo = SqliteOrderRepository()
repo.initialise()
NET = ("(SELECT o.order_id, o.customer_id, o.status, o.discount_percent, SUM(i.quantity*i.unit_price) gross, "
       "SUM(i.quantity*i.unit_price)*(1-o.discount_percent/100.0) net FROM orders o "
       "JOIN order_items i ON i.order_id=o.order_id GROUP BY o.order_id)")
Q3 = ("SELECT c.name customer, COUNT(*) orders, printf('%.2f', SUM(n.net)) total_net FROM customers c "
      "CROSS JOIN orders o ON o.customer_id=c.customer_id JOIN (SELECT o2.order_id, "
      "SUM(i.quantity*i.unit_price)*(1-o2.discount_percent/100.0) net FROM orders o2 JOIN order_items i "
      "ON i.order_id=o2.order_id GROUP BY o2.order_id) n ON n.order_id=o.order_id "
      "WHERE o.status<>'Cancelled' GROUP BY c.customer_id HAVING SUM(n.net)>80000 ORDER BY SUM(n.net) DESC")


def show(title, sql):
    print(f"\n--- {title}\n{sql}")
    cur = repo.execute(sql)
    if cur.description:
        print(" | ".join(d[0] for d in cur.description))
        for row in cur.fetchall():
            print(" | ".join(str(v) for v in row))
    else:
        print("rows affected:", cur.rowcount)


for sql in ("INSERT INTO products (product_code,name,unit_price) VALUES ('P900','Bad',-5)",
            "INSERT INTO products (product_code,name,unit_price) VALUES ('P001','Copy',5)",
            "INSERT INTO orders (customer_id,order_date) VALUES (99,'2026-12-01')",
            "INSERT INTO orders (customer_id,order_date,discount_percent) VALUES (1,'2026-12-01',35)",
            "INSERT INTO order_items (order_id,product_id,quantity,unit_price) VALUES (1001,1,1,65000)"):
    try:
        repo.execute(sql)
    except Exception as e:
        print(f"\n{sql}\n=> {e}")

show("Q1", f"SELECT n.order_id, c.name customer, n.status, printf('%.2f', n.net) net_amount FROM {NET} n "
     "JOIN customers c ON c.customer_id=n.customer_id WHERE n.status<>'Cancelled' ORDER BY n.net DESC")
show("Q2", "SELECT DISTINCT c.industry FROM customers c JOIN orders o ON o.customer_id=c.customer_id "
     "WHERE o.status<>'Cancelled' ORDER BY c.industry")
show("Q3", Q3)
show("Q4", "SELECT p.name product, SUM(i.quantity) total_qty FROM order_items i JOIN products p "
     "ON p.product_id=i.product_id JOIN orders o ON o.order_id=i.order_id WHERE o.status<>'Cancelled' "
     "GROUP BY p.product_id ORDER BY total_qty DESC, p.name LIMIT 3")
show("Q5", "SELECT name, product_code FROM products WHERE product_id NOT IN (SELECT i.product_id FROM order_items i "
     "JOIN orders o ON o.order_id=i.order_id WHERE o.status<>'Cancelled')")
show("Q6", "SELECT c.category_name category, COUNT(*) products, printf('%.2f',AVG(unit_price)) avg_price, "
     "printf('%.2f',MIN(unit_price)) min_price, printf('%.2f',MAX(unit_price)) max_price, SUM(stock_qty) total_stock "
     "FROM products p JOIN categories c ON c.category_id=p.category_id GROUP BY c.category_id ORDER BY category")
show("Q7 insert", "INSERT INTO customers (name,industry,city,email) VALUES "
     "('Zenith Logistics','Logistics','Coimbatore','accounts@zenith.example')")
show("Q7", "SELECT c.name customer, COUNT(o.order_id) order_count FROM customers c LEFT JOIN orders o "
     "ON o.customer_id=c.customer_id GROUP BY c.customer_id ORDER BY c.name")
show("Q7 delete", "DELETE FROM customers WHERE email='accounts@zenith.example'")
show("Q8 view", f"CREATE VIEW v_order_summary AS SELECT n.order_id, c.name customer_name, n.status, "
     "printf('%.2f',n.gross) gross_amount, n.discount_percent, printf('%.2f',n.net) net_amount, "
     "CASE WHEN ROUND(n.net,2)>=100000 THEN 'High Value' ELSE 'Standard' END priority "
     f"FROM {NET} n JOIN customers c ON c.customer_id=n.customer_id")
show("Q8", "SELECT * FROM v_order_summary WHERE priority='High Value'")
show("Plan before index", "EXPLAIN QUERY PLAN " + Q3)
show("Create index", "CREATE INDEX idx_orders_customer ON orders(customer_id)")
show("Plan after index", "EXPLAIN QUERY PLAN " + Q3)

PRICES = "SELECT name, printf('%.2f',unit_price) price FROM products WHERE category_id=2 ORDER BY product_id"
repo.execute("BEGIN")
repo.execute("UPDATE products SET unit_price=ROUND(unit_price*1.1,2) WHERE category_id=2")
show("B6 inside transaction", PRICES)
repo.execute("ROLLBACK")
show("B6 after ROLLBACK", PRICES)
