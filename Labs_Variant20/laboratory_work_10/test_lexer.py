import unittest
from lexer import tokenize,LexError
from main import format_table

POSITIVES=[
    ("x ** 2",[("ID","x"),("OP","**"),("INT","2")]),
    ("1..5",[("INT","1"),("OP",".."),("INT","5")]),
    ("1.5..2.0",[("FLOAT","1.5"),("OP",".."),("FLOAT","2.0")]),
    ("***",[("OP","**"),("OP","*")]),
    ("1..=5",[("INT","1"),("OP",".."),("OP","="),("INT","5")]),
    ("0xFE 0b101",[("INT","0xFE"),("INT","0b101")]),
    ("1e-5 2.5E+3",[("FLOAT","1e-5"),("FLOAT","2.5E+3")]),
    ('печать("a\\n");',[("KW","печать"),("SEP","("),("STR","a\n"),("SEP",")"),("SEP",";")]),
    ("x+=3 // skip\n y <= 4",[("ID","x"),("OP","+="),("INT","3"),("ID","y"),("OP","<="),("INT","4")]),
    ("/* x */ программа Т { } конец",[("KW","программа"),("ID","Т"),("SEP","{"),("SEP","}"),("ID","конец")]),
    ("123abc && !ложь",[("INT","123"),("ID","abc"),("OP","&&"),("OP","!"),("KW","ложь")]),
]
NEGATIVES=[
    ("abc.",1,4,"точка"),
    ("1.5.",1,4,"точка"),
    ("0x",1,1,"цифры"),
    ("1e+",1,4,"экспоненте"),
    ('"abc',1,1,"незакрытый"),
    ("/* abc",1,1,"незакрытый"),
    ("x\n$",2,1,"недопустимый"),
    ('"a\\q"',1,3,"escape"),
]


class LexerTests(unittest.TestCase):
    def test_positive(self):
        for src,expected in POSITIVES:
            with self.subTest(src=src):
                ts=tokenize(src)
                self.assertEqual([(t.kind,t.value) for t in ts[:-1]],expected)
                self.assertEqual(ts[-1].kind,"EOF")
                print(f"Вход: {src!r}\n{format_table(ts)}")

    def test_negative(self):
        for src,l,c,part in NEGATIVES:
            with self.subTest(src=src):
                with self.assertRaises(LexError) as ctx: tokenize(src)
                self.assertEqual((ctx.exception.line,ctx.exception.col),(l,c))
                self.assertIn(part,str(ctx.exception))
                print(f"Вход: {src!r}\n{ctx.exception}")

    def test_coordinates(self):
        ts=tokenize("a\n\t**b")
        self.assertEqual([(t.line,t.col) for t in ts],[(1,1),(2,5),(2,7),(2,8)])

    def test_categories(self):
        ts=tokenize('если a=1; b=0xE; c=0b1; x=1.5; печать("v"); x**2 .. 4 < 7 && !ложь')
        self.assertGreaterEqual(len({t.category for t in ts}),10)


if __name__=="__main__": unittest.main(verbosity=2)
