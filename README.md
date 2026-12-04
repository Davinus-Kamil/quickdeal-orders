# QuickDeal Order Manager (Part B)

Python command-line app + SQLite for QuickDeal Electronics: customers, products, orders, shipping with stock control, reports.

## Requirements
Python 3.10+ (SQLite is built in). No extra packages.

## Setup
```
git clone https://github.com/<your-username>/quickdeal-orders.git
cd quickdeal-orders
python --version
```

## Run the tests
```
python -m unittest discover -s tests -v
python make_test_report.py        # writes docs/test_report.md from the real run
```

## Run the SQL demo (B2/B3/B6 outputs)
```
python sql_demo.py
```

## Run the app
```
python main.py
```
On the first run the app creates `quickdeal.db` from `schema.sql` + `seed.sql`.

### How passwords are set
On first run the app asks you to type a password for `meera` (CLERK) and `karthik` (MANAGER). The password is never stored.
It is salted (16 random bytes) and hashed with PBKDF2-HMAC-SHA256 (200,000 rounds); `users.password_hash` holds `salt$hash`.
Delete `quickdeal.db` to start again with a fresh seeded database.

## Files
| File | Purpose |
|---|---|
| schema.sql, seed.sql | Tables/constraints and sample data |
| models.py, bulk_discount.py | Business classes, discount policies, exceptions |
| repository.py | Database access (interface + SQLite) |
| service.py | Business operations (place/ship/cancel, login, reports) |
| main.py | Menu (presentation layer) |
| b2_constraint_tests.py | Runs the 5 B2 constraint tests with expected vs actual |
| sql_demo.py | Runs constraint tests, queries Q1-Q8, price rollback |
| tests/test_quickdeal.py | 14 unit tests + 1 integration test (S1-S11) |
| docs/ | Requirements, diagrams, notes, test report, debugging log |
