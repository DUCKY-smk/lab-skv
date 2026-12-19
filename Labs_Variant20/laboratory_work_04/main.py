from random import Random
from math import isfinite, isclose
import sys


def insertion_sort(a):
    for i in range(1,len(a)):
        key=a[i]
        j=i-1
        while j>=0 and a[j]>key:
            a[j+1]=a[j]
            j-=1
        a[j+1]=key


def process(a):
    if not 1<=len(a)<=30 or not all(isfinite(x) for x in a):
        raise ValueError("Необходимо от 1 до 30 конечных чисел")
    product=1.0
    positives=0
    min_index=0
    for i,x in enumerate(a):
        if x>0:
            product*=x
            positives+=1
        if x<a[min_index]: min_index=i
    total=0.0
    for i in range(min_index): total+=a[i]
    odd_places=list(a[::2])
    even_places=list(a[1::2])
    insertion_sort(odd_places)
    insertion_sort(even_places)
    ordered=list(a)
    ordered[::2]=odd_places
    ordered[1::2]=even_places
    return product, positives, total, ordered


def generate(n,seed=None):
    if not 1<=n<=30: raise ValueError("n должно быть от 1 до 30")
    rng=Random(seed)
    return [round(rng.uniform(-5,5),3) for _ in range(n)]


def show(a):
    prod,count,total,ordered=process(a)
    print("Исходный массив:",a)
    print(f"Произведение положительных: {prod:.6g} (элементов: {count})")
    print(f"Сумма до первого минимума: {total:.6g}")
    print("Отсортированный массив:",ordered)
    return prod,count,total,ordered


def test():
    assert show([3,-2,1,-4,2])==(6,3,2,[1,-4,2,-2,3])
    assert show([-2,-1])==(1,0,0,[-2,-1])
    assert show([2,2,-3,-3])==(4,2,4,[-3,-3,2,2])
    show(generate(10,20))
    print("Все проверки пройдены.")


if __name__=="__main__":
    if "--test" in sys.argv: test()
    else:
        try: show(generate(int(input("Количество элементов (1–30): "))))
        except ValueError as e: print("Ошибка:",e)
