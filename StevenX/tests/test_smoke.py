import io
import contextlib
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import execute

def test_hello():
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        execute('PROGRAM Test\nLET x BE 2 + 3\nDISPLAY x\nEND PROGRAM')
    assert output.getvalue().strip() == "5"

def test_function_return():
    output = io.StringIO()
    src = """
FUNCTION ADD WITH a, b
    RETURN a + b
END FUNCTION
DISPLAY ADD(4, 6)
"""
    with contextlib.redirect_stdout(output):
        execute(src)
    assert output.getvalue().strip() == "10"

if __name__ == "__main__":
    test_hello()
    test_function_return()
    print("Smoke tests passed.")
