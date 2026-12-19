import math
import random
import sys
from lab02 import function, hit


def exact_area():
    a,b=(5-math.sqrt(21))/2,(5+math.sqrt(21))/2
    c,d=2-math.sqrt(3),2+math.sqrt(3)
    e,f=(3-math.sqrt(5))/2,(3+math.sqrt(5))/2
    def upper(x): return -x**3/3+5*x*x/2-x
    def middle(x): return x*x/2
    def lower(x): return -x**3/3+3*x*x/2-x
    return upper(c)-upper(a)+middle(d)-middle(c)+upper(b)-upper(d)+lower(f)-lower(e)


def monte_carlo(n, seed=None):
    if not 1<=n<=10000: raise ValueError("Число испытаний: 1–10000")
    rng=random.Random(seed)
    points=[]
    count=0
    for _ in range(n):
        x,y=rng.uniform(0,5),rng.uniform(-3,5)
        inside=hit(x,y)
        if inside: count+=1
        points.append((x,y,inside))
    area=40*count/n
    return points,count,area,exact_area()


def summary(n,seed=None):
    points,count,mc,exact=monte_carlo(n,seed)
    print(f"Испытаний: {n}; попаданий: {count}")
    print(f"Площадь Монте-Карло: {mc:.6f}; точная: {exact:.6f}")
    print(f"Доля от точной площади: {100*mc/exact:.2f}%; погрешность: {abs(mc-exact)/exact*100:.2f}%")
    return points


def draw(mode,n=10000):
    import turtle
    screen=turtle.Screen()
    screen.title("ЛР 7 • Вариант 20")
    screen.setup(width=950,height=750)
    screen.tracer(0)
    t=turtle.Turtle(visible=False)
    t.speed(0)
    scale=64
    def path(seq,color,width=2):
        t.penup(); t.pencolor(color); t.pensize(width)
        for i,(x,y) in enumerate(seq):
            t.goto(x*scale,y*scale)
            if i==0: t.pendown()
        t.penup()
    path([(-6,0),(6.5,0)],"#222222",1)
    path([(0,-4.5),(0,5)],"#222222",1)
    for x in range(-5,7):
        path([(x,-.06),(x,.06)],"#333333",1)
        t.goto(x*scale,-22); t.write(str(x),align="center",font=("Arial",10,"normal"))
    for y in range(-4,6):
        path([(-.06,y),(.06,y)],"#333333",1)
        if y: t.goto(-24,y*scale-7); t.write(str(y),align="center",font=("Arial",10,"normal"))
    if mode=="graph":
        path([(x/100,function(x/100)) for x in range(-400,601)],"#125d9b",3)
        t.goto(0,315); t.write("График функции (вариант 20)",align="center",font=("Arial",17,"bold"))
    else:
        points=summary(n,20)
        for x,y,inside in points:
            t.goto(x*scale,y*scale); t.dot(3,"#137d4f" if inside else "#a5a8b0")
        path([(i/100,(i/100-2)**2-3) for i in range(0,485) if (i/100-2)**2-3<=5],"#182838",2)
        path([(0,0),(5,5)],"#182838",2)
        path([(0,0),(4,-4)],"#182838",2)
        t.goto(0,315); t.write("Монте-Карло: зелёные точки внутри области",align="center",font=("Arial",16,"bold"))
    screen.update()
    screen.mainloop()


def test():
    assert math.isclose(function(2),2)
    assert 8<exact_area()<14
    points=summary(10000,20)
    estimate=40*sum(p[2] for p in points)/len(points)
    assert abs(estimate-exact_area())/exact_area()<.08
    print("Контроль площади и графика пройден.")


if __name__=="__main__":
    if "--test" in sys.argv: test()
    else:
        mode=sys.argv[1] if len(sys.argv)>1 else input("graph — график, mc — Монте-Карло: ")
        if mode not in ("graph","mc"): raise SystemExit("Введите graph или mc")
        draw(mode,int(sys.argv[2]) if len(sys.argv)>2 else 10000)
