-- Q1 Non-cancelled orders with customer name, status and net amount, highest net first (JOIN, WHERE, ORDER BY)
SELECT o.order_id, c.name AS customer, o.status,
       printf('%.2f', SUM(i.quantity * i.unit_price) * (1 - o.discount_percent / 100.0)) AS net_amount
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items i ON i.order_id = o.order_id
WHERE o.status <> 'Cancelled'
GROUP BY o.order_id
ORDER BY SUM(i.quantity * i.unit_price) * (1 - o.discount_percent / 100.0) DESC;

-- Q2 Industries of customers with at least one non-cancelled order, alphabetical (DISTINCT)
SELECT DISTINCT c.industry
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
WHERE o.status <> 'Cancelled'
ORDER BY c.industry;

-- Q3 Customers with number of non-cancelled orders and total net above 80,000, highest first (GROUP BY, HAVING)
SELECT c.name AS customer, COUNT(*) AS orders,
       printf('%.2f', SUM(g.gross * (1 - orders.discount_percent / 100.0))) AS total_net
FROM customers c
CROSS JOIN orders ON orders.customer_id = c.customer_id
JOIN (SELECT order_id, SUM(quantity * unit_price) AS gross FROM order_items GROUP BY order_id) g
  ON g.order_id = orders.order_id
WHERE orders.status <> 'Cancelled'
GROUP BY c.customer_id
HAVING SUM(g.gross * (1 - orders.discount_percent / 100.0)) > 80000
ORDER BY SUM(g.gross * (1 - orders.discount_percent / 100.0)) DESC;

-- Q4 Top 3 products by total quantity in non-cancelled orders; ties by product name A to Z (JOIN, SUM, ORDER BY, LIMIT)
SELECT p.name AS product, SUM(i.quantity) AS total_qty
FROM order_items i
JOIN products p ON p.product_id = i.product_id
JOIN orders o ON o.order_id = i.order_id
WHERE o.status <> 'Cancelled'
GROUP BY p.product_id
ORDER BY total_qty DESC, p.name ASC
LIMIT 3;

-- Q5 Products never sold in a non-cancelled order (subquery)
SELECT name, product_code
FROM products
WHERE product_id NOT IN (SELECT i.product_id
                         FROM order_items i
                         JOIN orders o ON o.order_id = i.order_id
                         WHERE o.status <> 'Cancelled');

-- Q6 Category summary: count, average, minimum, maximum price and total stock (COUNT, AVG, MIN, MAX, SUM)
SELECT c.category_name AS category, COUNT(*) AS products,
       printf('%.2f', AVG(p.unit_price)) AS avg_price,
       printf('%.2f', MIN(p.unit_price)) AS min_price,
       printf('%.2f', MAX(p.unit_price)) AS max_price,
       SUM(p.stock_qty) AS total_stock
FROM products p
JOIN categories c ON c.category_id = p.category_id
GROUP BY c.category_id
ORDER BY c.category_name;

-- Q7 Every customer with number of orders (cancelled included); insert Zenith Logistics first, delete it afterwards (LEFT JOIN, INSERT, DELETE)
INSERT INTO customers (name, industry, city, email)
VALUES ('Zenith Logistics', 'Logistics', 'Coimbatore', 'accounts@zenith.example');

SELECT c.name AS customer, COUNT(o.order_id) AS order_count
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id
ORDER BY c.name;

DELETE FROM customers WHERE email = 'accounts@zenith.example';

-- Q8 View v_order_summary, then the High Value rows
CREATE VIEW v_order_summary AS
SELECT o.order_id, c.name AS customer_name, o.status,
       printf('%.2f', SUM(i.quantity * i.unit_price)) AS gross_amount,
       o.discount_percent,
       printf('%.2f', SUM(i.quantity * i.unit_price) * (1 - o.discount_percent / 100.0)) AS net_amount,
       CASE WHEN ROUND(SUM(i.quantity * i.unit_price) * (1 - o.discount_percent / 100.0), 2) >= 100000
            THEN 'High Value' ELSE 'Standard' END AS priority
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items i ON i.order_id = o.order_id
GROUP BY o.order_id;

SELECT * FROM v_order_summary WHERE priority = 'High Value';

-- Q8 Index: create idx_orders_customer on orders(customer_id)
CREATE INDEX idx_orders_customer ON orders(customer_id);
