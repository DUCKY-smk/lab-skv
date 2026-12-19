from dataclasses import dataclass
from compiler import BINOPS
from vm import OPS


class Env:
    def __init__(self,parent=None): self.data={}; self.parent=parent
    def locate(self,name):
        if name in self.data: return self
        return self.parent.locate(name) if self.parent else None
    def get(self,name):
        e=self.locate(name)
        if e is None: raise RuntimeError("необъявленная переменная "+name)
        return e.data[name]
    def store(self,name,value): (self.locate(name) or self).data[name]=value


class Returned(Exception):
    def __init__(self,value): self.value=value


@dataclass
class Function:
    node:object
    env:Env


class Interpreter:
    def __init__(self): self.output=[]
    def run(self,tree):
        self.output=[]
        try: self.nodes(tree.body,Env())
        except Returned: pass
        return self.output[:]
    def expr(self,n,e):
        k=n.kind
        if k in ("Число","Строка"): return n.value
        if k=="Имя": return e.get(n.name)
        if k=="УнОп":
            x=self.expr(n.operand,e)
            return -x if n.op=="-" else +x if n.op=="+" else not x
        if k=="БинОп":
            a=self.expr(n.l,e)
            if n.op=="&&": return self.expr(n.r,e) if a else a
            if n.op=="||": return a if a else self.expr(n.r,e)
            return OPS[BINOPS[n.op]](a,self.expr(n.r,e))
        if k=="Вызов":
            f=self.expr(n.callee,e)
            args=[self.expr(a,e) for a in n.args]
            if not isinstance(f,Function): raise RuntimeError("вызов не-функции")
            if len(args)!=len(f.node.params): raise RuntimeError("неверное число аргументов")
            env=Env(f.env)
            env.data.update(zip(f.node.params,args))
            try: self.nodes(f.node.body,env)
            except Returned as r: return r.value
            return None
        raise TypeError(k)
    def nodes(self,body,env):
        for n in body:
            k=n.kind
            if k=="Объявл": env.data[n.name]=self.expr(n.init,env) if n.init else "" if n.typ=="строка" else 0
            elif k=="Присв":
                value=self.expr(n.expr,env)
                if n.op!="=": value=OPS[BINOPS[n.op[0]]](env.get(n.name),value)
                env.store(n.name,value)
            elif k=="Печать": self.output.append(" ".join(str(self.expr(x,env)) for x in n.args))
            elif k=="Если": self.nodes(n.then if self.expr(n.cond,env) else n.els or [],env)
            elif k=="Пока":
                while self.expr(n.cond,env): self.nodes(n.body,env)
            elif k=="Блок": self.nodes(n.body,env)
            elif k=="Возврат": raise Returned(self.expr(n.expr,env) if n.expr else None)
            elif k=="Функция": env.data[n.name]=Function(n,env)
            else: raise TypeError(k)
