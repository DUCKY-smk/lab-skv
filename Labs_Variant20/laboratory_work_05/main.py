from random import Random
from math import isfinite
import sys


def generate(n,seed=None):
    if not 1<=n<=30: raise ValueError("Размер матрицы — 1–30")
    rng=Random(seed)
    return [[round(rng.uniform(-10,10),2) for _ in range(n)] for _ in range(n)]


def extrema_columns(a):
    n=len(a)
    if not 1<=n<=30 or any(len(row)!=n for row in a) or not all(isfinite(x) for row in a for x in row):
        raise ValueError("Нужна непустая квадратная матрица конечных чисел")
    low=high=a[0][0]
    low_col=high_col=0
    for row in a:
        for j,x in enumerate(row):
            if x<low: low,low_col=x,j
            if x>high: high,high_col=x,j
    return low_col,high_col


def swap_columns(a,c1,c2):
    result=[row[:] for row in a]
    for row in result: row[c1],row[c2]=row[c2],row[c1]
    return result


def diagonal_sum(a):
    total=0.0
    for i in range(len(a)): total+=a[i][i]
    return total


def process(a):
    c1,c2=extrema_columns(a)
    b=swap_columns(a,c1,c2)
    return c1,c2,b,diagonal_sum(b)


def show(a):
    c1,c2,b,s=process(a)
    for title,m in [("Исходная матрица",a),("После перестановки",b)]:
        print(title)
        for row in m: print(" ".join(f"{x:9.2f}" for x in row))
    print(f"Столбцы минимума и максимума: {c1+1}, {c2+1}")
    print(f"Сумма главной диагонали: {s:.6g}")
    return c1,c2,b,s


def test():
    assert show([[1,9,2],[-7,1,3],[4,2,5]])==(0,1,[[9,1,2],[1,-7,3],[2,4,5]],7)
    assert show([[1]])==(0,0,[[1]],1)
    assert show([[4,2],[-4,3]])==(0,0,[[4,2],[-4,3]],7)
    show(generate(4,20))
    print("Все проверки пройдены.")


if __name__=="__main__":
    if "--test" in sys.argv: test()
    else:
        try: show(generate(int(input("Размер квадратной матрицы: "))))
        except ValueError as e: print("Ошибка:",e)
