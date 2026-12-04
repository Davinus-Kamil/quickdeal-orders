# B1 ER Diagram

```mermaid
erDiagram
    CATEGORIES ||--o{ PRODUCTS : "has"
    CUSTOMERS ||--o{ ORDERS : "places"
    ORDERS ||--|{ ORDER_ITEMS : "contains"
    PRODUCTS ||--o{ ORDER_ITEMS : "appears in"
    CATEGORIES { int category_id PK
      text category_name UK }
    CUSTOMERS { int customer_id PK
      text name
      text industry
      text city
      text email UK }
    PRODUCTS { int product_id PK
      text product_code UK
      text name
      int category_id FK
      real unit_price
      int stock_qty }
    ORDERS { int order_id PK
      int customer_id FK
      text order_date
      text status
      real discount_percent
      text cancel_reason }
    ORDER_ITEMS { int item_id PK
      int order_id FK
      int product_id FK
      int quantity
      real unit_price }
    USERS { int user_id PK
      text username UK
      text password_hash
      text role }
```
Cardinalities: customers 1-many orders; orders 1-many order_items; products 1-many order_items; categories 1-many products. So orders and products are many-to-many through order_items. `users` is standalone (login only).
