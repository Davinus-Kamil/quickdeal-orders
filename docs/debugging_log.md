# Debugging log

Three entries are required: one syntax error, one runtime error, one logical error.
Each entry records only what I actually saw on my own computer. Where a cause was not confirmed, it says so.

## Entry 1: Syntax error

- **Source:** DELIBERATE EXERCISE (I removed the colon on purpose to see a real syntax error and how Python reports it)
- **When:** 04-Dec-2026, about 15:36
- **What I did:** removed the colon at the end of `class StandardDiscount(DiscountPolicy):` in `models.py`, saved, and ran `py -m unittest discover -s tests -v`.
- **Symptom (exact text from my screen):**

```
PS C:\dev\quickdeal-orders> py -m unittest discover -s tests -v
test_quickdeal (unittest.loader._FailedTest.test_quickdeal) ... ERROR

======================================================================
ERROR: test_quickdeal (unittest.loader._FailedTest.test_quickdeal)
----------------------------------------------------------------------
ImportError: Failed to import test module: test_quickdeal
Traceback (most recent call last):
  File "C:\Users\davinus_m\AppData\Local\Python\pythoncore-3.15-64\Lib\unittest\loader.py", line 433, in _find_test_path
    module = self._get_module_from_name(name)
  File "C:\Users\davinus_m\AppData\Local\Python\pythoncore-3.15-64\Lib\unittest\loader.py", line 374, in _get_module_from_name
    __import__(name)
    ~~~~~~~~~~^^^^^^
  File "C:\dev\quickdeal-orders\tests\test_quickdeal.py", line 9, in <module>
    from bulk_discount import BulkOrderDiscount
  File "C:\dev\quickdeal-orders\bulk_discount.py", line 2, in <module>
    from models import StandardDiscount
  File "C:\dev\quickdeal-orders\models.py", line 27
    class StandardDiscount(DiscountPolicy)
                                          ^
SyntaxError: expected ':'


----------------------------------------------------------------------
Ran 1 test in 0.001s

FAILED (errors=1)
```

- **How I found the cause:** the last lines of the traceback name the file and the line (`models.py`, line 27), print that line, and put a ^ marker where the colon should be. The message says `SyntaxError: expected ':'`.
- **Fix:** put the colon back at the end of line 27 (typed by hand in VS Code).
- **Check:** [CONFIRM BEFORE SUBMITTING: run `py -m unittest discover -s tests -v` and write the result here, e.g. "Ran 16 tests ... OK"]
- **Lesson:** a syntax error stops Python before any code runs. The error appeared while importing `tests\test_quickdeal.py`, which imports `bulk_discount`, which imports `models`. Python stopped at `models.py`, so none of my real tests ran. `Ran 1 test` is just the failed import.

## Entry 2: Runtime error

- **Source:** REAL (met while setting up the project on my Windows laptop)
- **When:** 04-Dec-2026
- **What I did:** ran `py b2_constraint_tests.py` from the project folder.
- **Symptom (exact text):**

```
PermissionError: [Errno 13] Permission denied: 'C:\\dev\\quickdeal-orders\\schema.sql'
```

  The traceback came from `repository.py`, line 29, in `initialise()`, at `(BASE / name).read_text()`.

- **What I observed while investigating:**
  - The same error happened in the OneDrive folder and in `C:\dev`, so moving the project out of OneDrive did **not** help.
  - `Get-Content schema.sql` worked, and `py -c "print(open('schema.sql').read()[:40])"` worked.
  - `py -c "from repository import SqliteOrderRepository as R; r=R(); r.initialise(); print('init ok')"` printed `init ok`.
  - A tiny script `t.py` that only read the file failed with the same PermissionError.
  - `py -m unittest discover -s tests -v` passed all tests.
  - `attrib schema.sql` showed a normal file (flag A only).
- **Cause:** not confirmed. Reading the file failed only when Python started from a script file, and worked with `py -c`, with imports and inside unittest. Security software on the laptop is a possibility, but I did not confirm it.
- **Fix (workaround):** I start the project with `py -c "import module_name"` and `py -c "exec(open('file.py').read())"` instead of `py file.py`. With this the constraint tests printed PASS for all five checks.
- **Lesson:** a runtime error appears only when the line executes. Narrowing it down by changing one thing at a time showed what the problem was not, even though the cause stayed unknown.

## Entry 2b: Other real runtime/environment errors from the same setup (optional extra entries)

1. `python b2_constraint_tests.py` printed `Fatal Python error: Failed to import encodings module` and `ModuleNotFoundError: No module named 'encodings'`. The path printout showed the runtime inside `WindowsApps\PythonSoftwareFoundation.PythonManager...`. Using `py` (Python 3.15.2 in `AppData\Local\Python`) worked instead. Cause: not confirmed.
2. `py -3.11 ...` printed `[ERROR] Failed to launch 'C:\Python311\python.exe' (0x80070003)` and `This may be a corrupt install or a system configuration issue.` The 3.11 install is broken, so I did not use it.

## Entry 3: Logical error

- **Source:** [REAL / DELIBERATE EXERCISE: keep one word and delete the other]
- **When:** [date and time]
- **What I did:** [for the exercise: "In models.py, function `priority_for`, changed `net >= 100000` to `net > 100000`, saved, and ran the tests"]
- **Symptom:** the program ran with no crash, but one test failed. Exact text from my screen:

```
[PASTE THE FAIL: test_tc10_priority BLOCK HERE, including the AssertionError line]
```

- **How I found the cause:** [the AssertionError shows the actual value next to the expected value. The test name told me it was the priority rule (R4: 100,000 or more is High Value). I looked at `priority_for` and compared the operator with the rule]
- **Fix:** [put `>=` back]
- **Check:** [tests: Ran 16 tests ... OK; the test report shows TC10 PASS]
- **Lesson:** a logical error does not crash. Only a test with an exact boundary value (100,000.00) catches it, which is why TC10 tests 99,999.99 and 100,000.00.