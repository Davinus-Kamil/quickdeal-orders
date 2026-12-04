# B1 Technology Note
1. I chose Python because it is readable, has SQLite built in (`sqlite3`), and has `unittest` and `hashlib` in the standard library, so nothing extra is installed.
2. Compiled languages (Java, C++) are translated to machine code/bytecode before running and catch many errors early; interpreted languages (Python) run line by line, which is faster to develop but finds some errors only at run time.
3. Python is interpreted, which is why a runtime error appears only when that line executes.
4. Frontend: `main.py` menu (what the user sees). Backend: `service.py`, `models.py`, `repository.py` and SQLite.
5. This is a single-machine app; if it became client-server, the menu would be replaced by a web/mobile client calling a REST API on the same backend.
