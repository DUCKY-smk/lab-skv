from math import sqrt, isfinite, isclose
import sys


def calculate(m, n):
    if not isfinite(m) or not isfinite(n) or m <= 0 or n < 0:
        raise ValueError("Требуется m > 0, n >= 0 и конечные значения")
    denominator = sqrt(m**3 * n) + n*m + m*m - m
    scale = abs(sqrt(m**3*n)) + abs(n*m) + m*m + m
    if abs(denominator) <= 1e-14 * scale:
        raise ValueError("Знаменатель z1 равен нулю (или слишком близок к нулю)")
    z1 = ((m-1)*sqrt(m) - (n-1)*sqrt(n)) / denominator
    z2 = (sqrt(m)-sqrt(n))/m
    return z1, z2


def test():
    for m, n, expected in [(4, 1, .25), (9, 4, 1/9), (4, 4, 0), (4, 0, .5)]:
        z1, z2 = calculate(m,n)
        assert isclose(z1, expected, abs_tol=1e-12) and isclose(z2, expected, abs_tol=1e-12)
        print(f"m={m}, n={n}: z1={z1:.8f}, z2={z2:.8f}; OK")
    for m,n in [(0,2),(4,-1),(1,0)]:
        try: calculate(m,n)
        except ValueError as e: print(f"m={m}, n={n}: {e}; OK")
        else: raise AssertionError("Ожидалась ошибка")


if __name__ == "__main__":
    if "--test" in sys.argv: test()
    else:
        try:
            m, n = map(float, input("Введите m и n через пробел: ").split())
            z1, z2 = calculate(m,n)
            print(f"z1 = {z1:.10g}\nz2 = {z2:.10g}\nРазность = {abs(z1-z2):.3g}")
        except (ValueError, OverflowError) as e: print("Ошибка:", e)
