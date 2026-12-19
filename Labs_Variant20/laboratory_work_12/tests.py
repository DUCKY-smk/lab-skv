from pathlib import Path
from random import Random
from time import perf_counter
from statistics import mean
from parser import parse
from compiler import Compiler,Code,Instruction
from vm import VirtualMachine
from interpreter import Interpreter
from disasm import disasm


def compile_source(source):
    tree=parse(source)
    code,names=Compiler().compile(tree)
    return tree,code,names


def execute(source):
    tree,code,names=compile_source(source)
    result=VirtualMachine(names).run(code)
    assert result==Interpreter().run(tree),(source,result)
    return result


def program(body): return "программа Т { "+body+" } конец"


def benchmark():
    source=program("i : целое = 0; s : целое = 0; пока i < 2000 { s += i*i; i += 1; } печать(s);")
    tree,code,names=compile_source(source)
    native=compile("i=0\ns=0\nwhile i<2000:\n    s+=i*i\n    i+=1\nprint(s)","<native>","exec")
    def cpython():
        out=[]
        exec(native,{"print":lambda x:out.append(str(x))})
        return out
    functions=[("CPython",cpython),("AST",lambda:Interpreter().run(tree)),("ВМ",lambda:VirtualMachine(names).run(code))]
    results=[]
    expected=cpython()
    for name,fn in functions:
        durations=[]
        for _ in range(3):
            start=perf_counter(); actual=fn(); durations.append((perf_counter()-start)*1000)
            assert actual==expected
        results.append((name,*durations,mean(durations)))
    print(f"Замеры: 2000 итераций, {len(code.instructions)} инструкций, результат {expected[0]}; время в мс")
    print("Исполнитель       Замер 1      Замер 2      Замер 3      Среднее")
    for name,*times in results: print(f"{name:<14}"+"".join(f"{t:13.6f}" for t in times))
    small=program("x=3; печать(x*x+1);")
    _,small_code,small_names=compile_source(small)
    repeat=500
    start=perf_counter()
    for _ in range(repeat):
        assert VirtualMachine(small_names).run(small_code)==["10"]
    reuse=(perf_counter()-start)*1000
    start=perf_counter()
    for _ in range(repeat):
        _,c,n=compile_source(small)
        assert VirtualMachine(n).run(c)==["10"]
    rebuild=(perf_counter()-start)*1000
    print(f"Повторный запуск ({repeat} раз): готовый байткод {reuse:.3f} мс; разбор и компиляция каждый раз {rebuild:.3f} мс")
    return results


def test():
    source=program("x = 3; печать(x*x+1);")
    tree,code,names=compile_source(source)
    assert [i.op for i in code.instructions]==["LOAD_CONST","STORE_VAR","LOAD_VAR","LOAD_VAR","MUL","LOAD_CONST","ADD","PRINT","HALT"]
    print("Эталонный листинг:\n"+disasm(code,names))
    cases=[
        ("арифметика","печать(10-3, 10/2, 2**3);",["7 5.0 8"]),
        ("цепочка","a=1; b=a+2; c=b*3; печать(c);",["9"]),
        ("вложенные циклы","i=0; s=0; пока i<3 { j=0; пока j<2 { s+=1; j+=1; } i+=1; } печать(s);",["6"]),
        ("ветвление","x=5; если x<2 { печать(0); } иначе { печать(1); }",["1"]),
        ("короткое замыкание","печать(ложь && 1/0, истина || 1/0);",["False True"]),
        ("рекурсия","функция fact(n) { если n<=1 { возврат 1; } возврат n*fact(n-1); } печать(fact(5));",["120"]),
    ]
    for name,body,expected in cases:
        actual=execute(program(body))
        assert actual==expected,(name,actual)
        print(f"{name}: {actual}; OK")
    closure=Path(__file__).with_name("closure.src").read_text(encoding="utf-8")
    actual=execute(closure)
    assert actual==["11","13","105","14"]
    print("Замыкания, независимые окружения и сохранение состояния:",actual,"; OK")
    for source,cls in [(program("печать(1/0);"),ZeroDivisionError),(program("печать(x);"),RuntimeError)]:
        tree,code,names=compile_source(source)
        try: VirtualMachine(names).run(code)
        except cls as exc: print("Диагностика:",exc,"; OK")
        else: raise AssertionError("Ожидалась ошибка")
    malformed=Code("test",instructions=[Instruction("LOAD_CONST",0),Instruction("HALT")],consts=[1])
    try: VirtualMachine({}).run(malformed)
    except RuntimeError as e: print("Инвариант стека:",e,"; OK")
    else: raise AssertionError
    rng=Random(20)
    for _ in range(50):
        a,b,n=rng.randint(-10,10),rng.randint(1,10),rng.randint(1,30)
        text=program(f"i=0; s={a}; пока i<{n} {{ если i%2==0 {{ s+={b}; }} иначе {{ s-=1; }} i+=1; }} печать(s);")
        execute(text)
    print("50 случайных эквивалентных программ: 50/50 OK.")
    benchmark()
    print("Все проверки ЛР 12 пройдены.")


if __name__=="__main__": test()
