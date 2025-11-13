"""Simple test runner to execute the small pytest-style tests without pytest.

This is a convenience helper for environments without pytest available.
It imports the test module and runs functions with names starting with 'test_'.
"""
import inspect
import sys
import os


def run_module_tests(module_name: str) -> int:
    try:
        mod = __import__(module_name, fromlist=["*"])
    except Exception as exc:
        print(f"ERROR importing {module_name}: {exc}")
        return 2

    test_funcs = [
        getattr(mod, name)
        for name, obj in inspect.getmembers(mod)
        if inspect.isfunction(obj) and name.startswith("test_")
    ]

    failed = 0
    for func in test_funcs:
        try:
            print(f"RUN {module_name}.{func.__name__}()")
            func()
        except AssertionError as e:
            failed += 1
            print(f"FAIL {func.__name__}: {e}")
        except Exception as e:
            failed += 1
            print(f"ERROR {func.__name__}: {e}")

    if failed == 0:
        print("ALL TESTS PASSED")
        return 0
    else:
        print(f"{failed} test(s) failed")
        return 1


if __name__ == "__main__":
    # run tests in the tests package
    # ensure project root is on sys.path so `tests` imports work
    project_root = os.path.dirname(os.path.dirname(__file__))
    src_path = os.path.join(project_root, "src")
    # Prefer putting src/ at front so package imports resolve
    if src_path not in sys.path:
        sys.path.insert(0, src_path)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    rc = 0
    rc |= run_module_tests("tests.test_event_service")
    rc |= run_module_tests("tests.test_pdf_parser")
    sys.exit(rc)
