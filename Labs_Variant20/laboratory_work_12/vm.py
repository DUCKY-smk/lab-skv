from dataclasses import dataclass,field
import operator
from compiler import Code

UNBOUND=object()
OPS={"ADD":operator.add,"SUB":operator.sub,"MUL":operator.mul,"DIV":operator.truediv,
     "MOD":operator.mod,"POW":operator.pow,"EQ":operator.eq,"NE":operator.ne,
     "LT":operator.lt,"GT":operator.gt,"LE":operator.le,"GE":operator.ge,
     "RANGE":lambda a,b:list(range(a,b+1))}


class Environment:
    def __init__(self,size,parent=None):
        self.values=[UNBOUND]*size
        self.parent=parent

    def find(self,index):
        env=self
        while env is not None:
            if env.values[index] is not UNBOUND: return env
            env=env.parent
        return None

    def get(self,index):
        env=self.find(index)
        if env is None: raise RuntimeError(f"необъявленная переменная (слот {index})")
        return env.values[index]

    def declare(self,index,value): self.values[index]=value
    def store(self,index,value):
        env=self.find(index)
        (self if env is None else env).declare(index,value)


@dataclass
class Closure:
    code:Code
    environment:Environment


@dataclass
class Frame:
    code:Code
    environment:Environment
    ip:int=0
    stack:list=field(default_factory=list)


class VirtualMachine:
    def __init__(self,names,limit=1_000_000):
        self.names=names
        self.limit=limit
        self.output=[]
        self.executed=0

    def run(self,code):
        self.output=[]
        self.executed=0
        frames=[Frame(code,Environment(len(self.names)))]
        while frames:
            f=frames[-1]
            s=f.stack
            if f.ip>=len(f.code.instructions): raise RuntimeError("нет HALT/RET")
            ins=f.code.instructions[f.ip]
            f.ip+=1
            self.executed+=1
            if self.executed>self.limit: raise RuntimeError("превышен лимит инструкций")
            op,arg=ins.op,ins.arg
            def pop():
                if not s: raise RuntimeError("нарушен инвариант стека")
                return s.pop()
            if op=="LOAD_CONST": s.append(f.code.consts[arg])
            elif op=="LOAD_VAR": s.append(f.environment.get(arg))
            elif op=="STORE_VAR": f.environment.store(arg,pop())
            elif op=="DECLARE_VAR": f.environment.declare(arg,pop())
            elif op in OPS:
                right,left=pop(),pop()
                s.append(OPS[op](left,right))
            elif op=="UMINUS": s.append(-pop())
            elif op=="UPLUS": s.append(+pop())
            elif op=="NOT": s.append(not pop())
            elif op=="DUP":
                value=pop(); s.extend([value,value])
            elif op=="POP": pop()
            elif op in ("JUMP_FWD","LOOP"): f.ip=arg
            elif op=="JUMP_IF_FALSE":
                if not pop(): f.ip=arg
            elif op=="JUMP_IF_TRUE":
                if pop(): f.ip=arg
            elif op=="PRINT":
                values=[pop() for _ in range(arg)][::-1]
                self.output.append(" ".join(map(str,values)))
            elif op=="MAKE_FUNCTION":
                s.append(Closure(f.code.consts[arg],f.environment))
            elif op=="CALL":
                args=[pop() for _ in range(arg)][::-1]
                closure=pop()
                if not isinstance(closure,Closure): raise RuntimeError("вызов не-функции")
                if len(args)!=len(closure.code.params): raise RuntimeError("неверное число аргументов")
                env=Environment(len(self.names),closure.environment)
                for slot,value in zip(closure.code.params,args): env.declare(slot,value)
                frames.append(Frame(closure.code,env))
            elif op=="RET":
                value=pop()
                if s: raise RuntimeError("стек не пуст после RET")
                frames.pop()
                if frames: frames[-1].stack.append(value)
            elif op=="HALT":
                if s: raise RuntimeError("стек не пуст после HALT")
                if len(frames)!=1: raise RuntimeError("HALT внутри функции")
                frames.pop()
            else: raise RuntimeError("неизвестная инструкция "+str(op))
        return self.output[:]
