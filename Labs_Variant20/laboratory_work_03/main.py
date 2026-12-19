import math
import random
import sys
from pathlib import Path
from lab02 import function, hit


def interval(start, end, step):
    if not all(map(math.isfinite,(start,end,step))) or step <= 0 or end < start:
        raise ValueError("Требуется начало <= конец и положительный шаг")
    count=int(math.floor((end-start)/step+1e-10))+1
    if count>100000: raise ValueError("Слишком много строк")
    i=0
    while i<count:
        yield start+i*step
        i+=1


def function_table(start,end,step):
    return [(x,function(x)) for x in interval(start,end,step)]


def trials(seed=None):
    rng=random.Random(seed)
    result=[]
    for _ in range(10):
        x,y=rng.uniform(0,5),rng.uniform(-3,5)
        result.append((x,y,hit(x,y)))
    return result


def arccos_series(x, eps):
    if not math.isfinite(x) or not -1<x<1 or not math.isfinite(eps) or eps<=0:
        raise ValueError("Требуется |x| < 1 и eps > 0")
    term=x
    total=term
    n=0
    while True:
        next_term=term*x*x*(2*n+1)**2/((2*n+2)*(2*n+3))
        if abs(next_term)/(1-x*x) <= eps: break
        total+=next_term
        term=next_term
        n+=1
        if n>1000000: raise ValueError("Слишком медленная сходимость")
    return math.pi/2-total,n+1


def series_table(start,end,step,eps):
    return [(x,*arccos_series(x,eps)) for x in interval(start,end,step)]


def display(rows, header, fmt):
    text=header+"\n"+"-"*len(header)+"\n"+"\n".join(fmt(row) for row in rows)
    print(text)
    return text


def test():
    rows=function_table(-4,6,1)
    assert len(rows)==11 and rows[0]==(-4,2) and rows[-1]==(6,-1)
    display(rows,"     x          y",lambda r:f"{r[0]:7.2f} {r[1]:12.6f}")
    shooting=trials(20)
    assert len(shooting)==10 and all(h==hit(x,y) for x,y,h in shooting)
    display(shooting,"     x          y       результат",lambda r:f"{r[0]:7.3f} {r[1]:10.3f} {'попадание' if r[2] else 'промах'}")
    rows=series_table(-.8,.8,.2,1e-7)
    assert all(abs(y-math.acos(x))<=1e-7 for x,y,n in rows)
    display(rows,"     x       arccos(x)    членов",lambda r:f"{r[0]:7.2f} {r[1]:14.9f} {r[2]:7d}")
    for args in [(1,1e-4),(0,0)]:
        try: arccos_series(*args)
        except ValueError as e: print(e)
        else: raise AssertionError
    print("Все проверки пройдены.")


if __name__=="__main__":
    if "--test" in sys.argv: test()
    else:
        try:
            mode=input("1 — таблица графика; 2 — 10 испытаний; 3 — ряд arccos: ")
            if mode=="1":
                a,b,h=map(float,input("Начало, конец и шаг: ").split())
                text=display(function_table(a,b,h),"     x          y",lambda r:f"{r[0]:7.2f} {r[1]:12.6f}")
            elif mode=="2":
                text=display(trials(),"     x          y       результат",lambda r:f"{r[0]:7.3f} {r[1]:10.3f} {'попадание' if r[2] else 'промах'}")
            elif mode=="3":
                a,b,h,e=map(float,input("Начало, конец, шаг, eps: ").split())
                text=display(series_table(a,b,h,e),"     x       arccos(x)    членов",lambda r:f"{r[0]:7.2f} {r[1]:14.9f} {r[2]:7d}")
            else: raise ValueError("Неизвестный режим")
            Path("output.txt").write_text(text,encoding="utf-8")
        except ValueError as e: print("Ошибка:",e)
