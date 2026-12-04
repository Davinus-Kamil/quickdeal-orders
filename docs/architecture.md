# B1 Three-tier Architecture

```mermaid
flowchart TD
    A["Presentation tier: main.py (menu, input validation)"] --> B["Business tier: service.py + models.py + bulk_discount.py (rules, discounts, roles)"]
    B --> C["Data access tier: repository.py (parameterised SQL, transactions)"]
    C --> D[("SQLite database: quickdeal.db")]
```
Each layer only talks to the layer below it. main.py never writes SQL; repository.py never contains business rules.
