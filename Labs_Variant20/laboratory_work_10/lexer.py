from tokens import *


class LexError(Exception):
    def __init__(self,msg,line,col):
        self.msg,self.line,self.col=msg,line,col
        super().__init__(msg)

    def __str__(self): return f"LexError [{self.line}:{self.col}]: {self.msg}"


def digit(ch): return bool(ch) and ch in "0123456789"
def letter(ch): return bool(ch) and (ch=="_" or "a"<=ch<="z" or "A"<=ch<="Z" or "а"<=ch<="я" or "А"<=ch<="Я" or ch in "Ёё")


class Lexer:
    def __init__(self,source):
        self.src=source
        self.pos=0
        self.line=1
        self.col=1

    def peek(self,offset=0):
        i=self.pos+offset
        return self.src[i] if i<len(self.src) else ""

    def advance(self):
        ch=self.peek()
        if not ch: return ""
        self.pos+=1
        if ch=="\n": self.line+=1; self.col=1
        elif ch=="\t": self.col+=4
        else: self.col+=1
        return ch

    def error(self,msg): return LexError(msg,self.line,self.col)

    def read_identifier(self):
        line,col,start=self.line,self.col,self.pos
        while letter(self.peek()) or digit(self.peek()): self.advance()
        s=self.src[start:self.pos]
        return Token(KW if s in KEYWORDS else ID,s,line,col,"keyword" if s in KEYWORDS else "identifier")

    def read_number(self):
        line,col,start=self.line,self.col,self.pos
        if self.peek()=="0" and self.peek(1) and self.peek(1) in "xXbB":
            prefix=self.advance()+self.advance()
            alphabet="0123456789abcdefABCDEF" if prefix.lower()=="0x" else "01"
            if not self.peek() or self.peek() not in alphabet:
                raise LexError(f"ожидаются цифры после {prefix}",line,col)
            while self.peek() and self.peek() in alphabet: self.advance()
            if digit(self.peek()): raise self.error("недопустимая цифра в литерале")
            return Token(INT,self.src[start:self.pos],line,col,"hex" if prefix.lower()=="0x" else "binary")
        while digit(self.peek()): self.advance()
        real=False
        if self.peek()=="." and digit(self.peek(1)):
            real=True; self.advance()
            while digit(self.peek()): self.advance()
        if self.peek() and self.peek() in "eE":
            real=True; self.advance()
            if self.peek() and self.peek() in "+-": self.advance()
            if not digit(self.peek()): raise self.error("ожидаются цифры в экспоненте")
            while digit(self.peek()): self.advance()
        return Token(FLOAT if real else INT,self.src[start:self.pos],line,col,"real" if real else "decimal")

    def read_string(self):
        line,col=self.line,self.col
        self.advance()
        result=[]
        escapes={"n":"\n","t":"\t",'"':'"',"\\":"\\"}
        while True:
            ch=self.peek()
            if not ch: raise LexError("незакрытый строковый литерал",line,col)
            if ch=="\n": raise self.error("перевод строки внутри литерала")
            if ch=='"':
                self.advance()
                return Token(STR,"".join(result),line,col,"string")
            if ch=="\\":
                sl,sc=self.line,self.col
                self.advance()
                esc=self.advance()
                if esc not in escapes: raise LexError(f"неизвестная escape-последовательность: {esc!r}",sl,sc)
                result.append(escapes[esc])
            else: result.append(self.advance())

    def skip_line_comment(self):
        while self.peek() not in ("","\n"): self.advance()

    def skip_block_comment(self):
        line,col=self.line,self.col
        self.advance(); self.advance()
        while self.peek():
            if self.peek()=="*" and self.peek(1)=="/":
                self.advance(); self.advance(); return
            self.advance()
        raise LexError("незакрытый блочный комментарий",line,col)

    def read_operator(self):
        line,col=self.line,self.col
        pair=self.peek()+self.peek(1)
        if pair in DOUBLE:
            self.advance(); self.advance(); value=pair
        else:
            value=self.peek()
            if value not in SINGLE: raise self.error("одиночная точка или неизвестный оператор")
            self.advance()
        if value in PUNCT: return Token(SEP,value,line,col,"separator")
        if value in ("=","+=","-="): category="assignment"
        elif value in ("==","!=","<",">","<=",">="): category="comparison"
        elif value in ("&&","||","!"): category="logical"
        elif value=="..": category="range"
        else: category="arithmetic"
        return Token(OP,value,line,col,category)

    def tokenize(self):
        result=[]
        while self.peek():
            ch=self.peek()
            if ch.isspace(): self.advance()
            elif ch=="#" or ch=="/" and self.peek(1)=="/": self.skip_line_comment()
            elif ch=="/" and self.peek(1)=="*": self.skip_block_comment()
            elif digit(ch) or (ch=="." and digit(self.peek(1))): result.append(self.read_number())
            elif letter(ch): result.append(self.read_identifier())
            elif ch=='"': result.append(self.read_string())
            elif ch in SINGLE or ch+self.peek(1) in DOUBLE or ch==".": result.append(self.read_operator())
            else: raise self.error(f"недопустимый символ {ch!r}")
        return result+[Token(EOF,"",self.line,self.col,"end")]


def tokenize(source): return Lexer(source).tokenize()
