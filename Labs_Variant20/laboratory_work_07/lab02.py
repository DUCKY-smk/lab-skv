from math import sqrt, isfinite, isclose
import sys


def function(x):
    if not isfinite(x) or not -4 <= x <= 6:
        raise ValueError("x должен принадлежать [-4, 6]")
    if x <= 0:
        return -x/2
    if x <= 2:
        return 2-sqrt(max(0, 4-x*x))
    if x <= 4:
        return sqrt(max(0, 4-(x-2)**2))
    return -(x-4)/2


def hit(x,y):
    if not isfinite(x) or not isfinite(y):
        raise ValueError("Координаты должны быть конечными")
    p = (x-2)**2-3
    return x >= 0 and ((0 <= y <= x and y >= p) or (y <= -x and y >= p))


def test():
    for x, expected in [(-4,2),(-2,1),(0,0),(1,2-sqrt(3)),(2,2),(3,sqrt(3)),(4,0),(6,-1)]:
        y=function(x)
        assert isclose(y,expected,abs_tol=1e-12)
        print(f"x={x:4g} -> y={y:.6f}; OK")
    for x,y,expected in [(2,1,True),(2,-2.5,True),(2,-1,False),(0,0,False),(4,2,True),(4,-1,False),(1,1,True),(-1,1,False)]:
        result=hit(x,y)
        assert result==expected
        print(f"({x}, {y}): {'попадание' if result else 'промах'}; OK")
    try: function(7)
    except ValueError as e: print(f"x=7: {e}; OK")
    else: raise AssertionError


if __name__ == "__main__":
    if "--test" in sys.argv: test()
    else:
        try:
            choice=input("1 — функция, 2 — точка: ")
            if choice=="1": print(f"y = {function(float(input('x = '))):.8g}")
            elif choice=="2":
                x,y=map(float,input("Введите x y: ").split())
                print("Точка попала в область" if hit(x,y) else "Точка вне области")
            else: print("Неизвестный режим")
        except ValueError as e: print("Ошибка:",e)
