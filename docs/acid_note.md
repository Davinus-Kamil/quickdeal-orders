# B6 ACID in QuickDeal
- **Atomicity:** shipping order 1008 reduces P003, then P001 fails; the whole transaction rolls back so P003 stays 110.
- **Consistency:** CHECK, UNIQUE and FOREIGN KEY rules mean the database never holds a discount of 35%, a duplicate product code or an order for customer 99.
- **Isolation:** two users shipping orders at the same time cannot see each other's half-finished stock changes; SQLite locks the database during a write transaction.
- **Durability:** once COMMIT succeeds (order 1002 shipped), the stock change is saved in quickdeal.db even if the program or computer stops.
