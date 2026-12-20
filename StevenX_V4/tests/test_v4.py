import contextlib, io, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from main import execute, VERSION
from Engine.errors import LexerError, ParseError, RuntimeErrorSX

class ProductionTests(unittest.TestCase):
    def capture(self, source):
        out=io.StringIO()
        with contextlib.redirect_stdout(out): execute(source)
        return out.getvalue().strip()
    def test_version(self): self.assertEqual(VERSION,"4.0.0")
    def test_hello(self): self.assertEqual(self.capture('PROGRAM T\nDISPLAY "ok"\nEND PROGRAM'),"ok")
    def test_function_and_return(self): self.assertEqual(self.capture('FUNCTION ADD WITH a, b\nRETURN a+b\nEND FUNCTION\nDISPLAY ADD(4,6)'),"10")
    def test_v3_boolean_repeat_validation(self):
        with self.assertRaises(RuntimeErrorSX): execute('REPEAT TRUE TIMES\nDISPLAY "bad"\nEND REPEAT')
    def test_external_image_library(self):
        with tempfile.TemporaryDirectory() as d:
            old=Path.cwd()
            try:
                import os; os.chdir(d)
                execute('IMPORT IMAGE\nIMPORT FILES\nLET c BE IMAGE.NEW(20,20,"white")\nFILES.WRITE("' + str(Path(d)/'sample.svg') + '", c.SVG_TEXT())')
                self.assertIn('<svg',(Path(d)/'sample.svg').read_text())
            finally: os.chdir(old)
    def test_external_library_member_call(self):
        self.assertEqual(self.capture('IMPORT TEXT\nDISPLAY TEXT.UPPER("hello")'),"HELLO")
    def test_lexer_location(self):
        with self.assertRaises(LexerError) as cm: execute('@','bad.sx')
        self.assertIn('bad.sx:1:1',str(cm.exception))
    def test_parse_location(self):
        with self.assertRaises(ParseError) as cm: execute('LET x BE','bad.sx')
        self.assertIn('bad.sx:',str(cm.exception))
    def test_runtime_location(self):
        with self.assertRaises(RuntimeErrorSX) as cm: execute('DISPLAY missing','bad.sx')
        self.assertIn('bad.sx:1:',str(cm.exception))
    def test_game_import_dependency_message_or_import(self):
        try: import pygame
        except ImportError:
            with self.assertRaises(RuntimeErrorSX) as cm: execute('IMPORT GAME\nLET w BE GAME.NEW(100,100)')
            self.assertIn('Pygame',str(cm.exception))

if __name__=='__main__': unittest.main()
