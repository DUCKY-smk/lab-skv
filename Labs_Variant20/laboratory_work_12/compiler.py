from dataclasses import dataclass,field

BINOPS={"+":"ADD","-":"SUB","*":"MUL","/":"DIV","%":"MOD","**":"POW","==":"EQ","!=":"NE","<":"LT",">":"GT","<=":"LE",">=":"GE","..":"RANGE"}


@dataclass(frozen=True)
class Instruction:
    op:str
    arg:object=None


@dataclass
class Code:
    name:str
    params:tuple=()
    instructions:list=field(default_factory=list)
    consts:list=field(default_factory=list)


class Compiler:
    def __init__(self):
        self.names={}
        self.code=Code("<program>")

    def slot(self,name):
        if name not in self.names: self.names[name]=len(self.names)
        return self.names[name]

    def const(self,value):
        for i,v in enumerate(self.code.consts):
            if not isinstance(value,Code) and type(v) is type(value) and v==value: return i
        self.code.consts.append(value)
        return len(self.code.consts)-1

    def emit(self,op,arg=None):
        self.code.instructions.append(Instruction(op,arg))
        return len(self.code.instructions)-1

    def patch(self,index):
        op=self.code.instructions[index].op
        self.code.instructions[index]=Instruction(op,len(self.code.instructions))

    def compile(self,tree):
        self.code=Code(tree.name)
        self.nodes(tree.body)
        self.emit("HALT")
        return self.code,dict(self.names)

    def expr(self,n):
        k=n.kind
        if k in ("Число","Строка"): self.emit("LOAD_CONST",self.const(n.value))
        elif k=="Имя": self.emit("LOAD_VAR",self.slot(n.name))
        elif k=="УнОп":
            self.expr(n.operand)
            self.emit({"-":"UMINUS","+":"UPLUS","!":"NOT"}[n.op])
        elif k=="БинОп":
            self.expr(n.l)
            if n.op in ("&&","||"):
                self.emit("DUP")
                jump=self.emit("JUMP_IF_FALSE" if n.op=="&&" else "JUMP_IF_TRUE")
                self.emit("POP")
                self.expr(n.r)
                self.patch(jump)
            else:
                self.expr(n.r)
                self.emit(BINOPS[n.op])
        elif k=="Вызов":
            self.expr(n.callee)
            for arg in n.args: self.expr(arg)
            self.emit("CALL",len(n.args))
        else: raise TypeError(f"неизвестное выражение: {k}")

    def nodes(self,body):
        for n in body: self.stmt(n)

    def stmt(self,n):
        k=n.kind
        if k=="Объявл":
            if n.init is None: self.emit("LOAD_CONST",self.const("" if n.typ=="строка" else 0))
            else: self.expr(n.init)
            self.emit("DECLARE_VAR",self.slot(n.name))
        elif k=="Присв":
            if n.op!="=": self.emit("LOAD_VAR",self.slot(n.name))
            self.expr(n.expr)
            if n.op!="=": self.emit(BINOPS[n.op[0]])
            self.emit("STORE_VAR",self.slot(n.name))
        elif k=="Печать":
            for arg in n.args: self.expr(arg)
            self.emit("PRINT",len(n.args))
        elif k=="Если":
            self.expr(n.cond)
            otherwise=self.emit("JUMP_IF_FALSE")
            self.nodes(n.then)
            if n.els is not None:
                end=self.emit("JUMP_FWD")
                self.patch(otherwise)
                self.nodes(n.els)
                self.patch(end)
            else: self.patch(otherwise)
        elif k=="Пока":
            start=len(self.code.instructions)
            self.expr(n.cond)
            end=self.emit("JUMP_IF_FALSE")
            self.nodes(n.body)
            self.emit("LOOP",start)
            self.patch(end)
        elif k=="Блок": self.nodes(n.body)
        elif k=="Возврат":
            if n.expr is not None: self.expr(n.expr)
            else: self.emit("LOAD_CONST",self.const(None))
            self.emit("RET")
        elif k=="Функция":
            outer=self.code
            params=tuple(self.slot(p) for p in n.params)
            self.code=Code(n.name,params)
            self.nodes(n.body)
            self.emit("LOAD_CONST",self.const(None))
            self.emit("RET")
            inner=self.code
            self.code=outer
            self.emit("MAKE_FUNCTION",self.const(inner))
            self.emit("DECLARE_VAR",self.slot(n.name))
        else: raise TypeError(f"неизвестный оператор: {k}")
