from dataclasses import dataclass

KW, ID, INT, FLOAT, STR, OP, SEP, EOF = "KW ID INT FLOAT STR OP SEP EOF".split()
KEYWORDS = set("если иначе пока возврат функция истина ложь программа печать целое цел вещ вещественное строка".split())
DOUBLE = {"==","!=","<=",">=","+=","-=","&&","||","++","**",".."}
SINGLE = set("+-*/%=<>!(){}[],;:")
PUNCT = set("(){}[],;:")


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    line: int
    col: int
    category: str = ""

    @property
    def type(self): return self.kind

    def __repr__(self):
        return f"{self.kind}/{self.category}({self.value!r}) [{self.line}:{self.col}]"
