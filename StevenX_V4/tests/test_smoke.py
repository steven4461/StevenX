import contextlib, io
from main import execute

def test_hello():
    out=io.StringIO()
    with contextlib.redirect_stdout(out): execute('PROGRAM Test\nLET x BE 2+3\nDISPLAY x\nEND PROGRAM')
    assert out.getvalue().strip()=="5"

def test_expression_statement():
    out=io.StringIO()
    src='IMPORT IMAGE\nLET c BE IMAGE.NEW(10,10)\nc.RECT(1,1,5,5,"red")\nDISPLAY LENGTH(c.SVG_TEXT())'
    with contextlib.redirect_stdout(out): execute(src)
    assert int(out.getvalue().strip())>0
