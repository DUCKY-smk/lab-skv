from lexer import tokenize
from tokens import KW,ID,INT,FLOAT,STR,OP,SEP,EOF
from ast_nodes import Node

TYPES={"целое","цел","вещ","вещественное","строка"}


class ParseError(Exception):
    def __init__(self,msg,tok):
        self.msg,self.tok=msg,tok
        super().__init__(msg)

    def __str__(self): return f"ParseError [{self.tok.line}:{self.tok.col}]: {self.msg}"


class Parser:
    def __init__(self,tokens): self.tokens,self.pos=tokens,0
    def peek(self,k=0): return self.tokens[min(self.pos+k,len(self.tokens)-1)]
    def next(self):
        token=self.peek()
        if self.pos<len(self.tokens)-1: self.pos+=1
        return token
    def match(self,kind=None,value=None):
        t=self.peek()
        if kind is None and value is not None:
            if value in ("(",")","{","}","[","]",";",",",":"): kind=SEP
            elif value in ("=","+=","-=","**",".."): kind=OP
            elif value=="конец":
                if t.kind not in (ID,KW): return None
        if (kind is None or t.kind==kind) and (value is None or t.value==value): return self.next()
        return None
    def expect(self,kind=None,value=None):
        t=self.match(kind,value)
        if t is None: raise ParseError(f"ожидалось {value if value is not None else kind}, получено {self.peek().value!r}",self.peek())
        return t

    def parse_program(self):
        self.expect(KW,"программа")
        name=self.expect(ID).value
        body=self.parse_block()
        self.expect(value="конец")
        self.expect(EOF)
        return Node("Программа",name=name,body=body)

    def parse_block(self):
        self.expect(value="{")
        result=[]
        while self.peek().value!="}":
            if self.peek().kind==EOF: raise ParseError("ожидалось }",self.peek())
            result.append(self.parse_statement())
        self.expect(value="}")
        return result

    def parse_statement(self):
        t=self.peek()
        if t.kind==KW and t.value=="если":
            self.next()
            cond=self.parse_expression()
            then=self.parse_block()
            els=self.parse_block() if self.match(KW,"иначе") else None
            return Node("Если",cond=cond,then=then,els=els)
        if t.kind==KW and t.value=="пока":
            self.next()
            return Node("Пока",cond=self.parse_expression(),body=self.parse_block())
        if t.kind==KW and t.value=="печать":
            self.next()
            args=[]
            if self.match(value="("):
                if self.peek().value!=")":
                    args.append(self.parse_expression())
                    while self.match(value=","): args.append(self.parse_expression())
                self.expect(value=")")
            self.expect(value=";")
            return Node("Печать",args=args)
        if t.kind==KW and t.value=="возврат":
            self.next()
            expr=None if self.peek().value==";" else self.parse_expression()
            self.expect(value=";")
            return Node("Возврат",expr=expr)
        if t.kind==SEP and t.value=="{": return Node("Блок",body=self.parse_block())
        if t.kind==KW and t.value=="функция":
            self.next()
            name=self.expect(ID).value
            self.expect(value="(")
            params=[]
            if self.peek().value!=")":
                params.append(self.expect(ID).value)
                while self.match(value=","): params.append(self.expect(ID).value)
            if len(set(params))!=len(params): raise ParseError("повтор параметра",self.peek())
            self.expect(value=")")
            return Node("Функция",name=name,params=params,body=self.parse_block())
        if t.kind==ID:
            name=self.next().value
            if self.match(value=":"):
                typ=self.peek()
                if typ.kind!=KW or typ.value not in TYPES: raise ParseError("ожидалось имя типа",typ)
                self.next()
                init=self.parse_expression() if self.match(value="=") else None
                self.expect(value=";")
                return Node("Объявл",name=name,typ=typ.value,init=init)
            op=self.expect(OP)
            if op.value not in ("=","+=","-="): raise ParseError("ожидалось присваивание",op)
            expr=self.parse_expression()
            self.expect(value=";")
            return Node("Присв",name=name,op=op.value,expr=expr)
        raise ParseError("ожидался оператор",t)

    def chain(self,lower,operators):
        node=lower()
        while self.peek().kind==OP and self.peek().value in operators:
            op=self.next().value
            node=Node("БинОп",op=op,l=node,r=lower())
        return node

    def parse_expression(self): return self.parse_or()
    def parse_or(self): return self.chain(self.parse_and,{"||"})
    def parse_and(self): return self.chain(self.parse_cmp,{"&&"})
    def parse_cmp(self): return self.chain(self.parse_range,{"==","!=","<",">","<=",">="})
    def parse_range(self): return self.chain(self.parse_sum,{".."})
    def parse_sum(self): return self.chain(self.parse_term,{"+","-"})
    def parse_term(self): return self.chain(self.parse_unary,{"*","/","%"})
    def parse_unary(self):
        if self.peek().kind==OP and self.peek().value in ("!","-","+"):
            return Node("УнОп",op=self.next().value,operand=self.parse_unary())
        return self.parse_power()
    def parse_power(self):
        left=self.parse_primary()
        if self.match(OP,"**"):
            return Node("БинОп",op="**",l=left,r=self.parse_unary())
        return left
    def parse_primary(self):
        t=self.next()
        if t.kind==INT:
            base=16 if t.value.lower().startswith("0x") else 2 if t.value.lower().startswith("0b") else 10
            node=Node("Число",value=int(t.value,base))
        elif t.kind==FLOAT: node=Node("Число",value=float(t.value))
        elif t.kind==STR: node=Node("Строка",value=t.value)
        elif t.value in ("истина","ложь"): node=Node("Число",value=t.value=="истина")
        elif t.kind==ID: node=Node("Имя",name=t.value)
        elif t.value=="(":
            node=self.parse_expression()
            self.expect(value=")")
        else: raise ParseError("ожидалось выражение",t)
        while self.match(value="("):
            args=[]
            if self.peek().value!=")":
                args.append(self.parse_expression())
                while self.match(value=","): args.append(self.parse_expression())
            self.expect(value=")")
            node=Node("Вызов",callee=node,args=args)
        return node


def parse(source): return Parser(tokenize(source)).parse_program()
