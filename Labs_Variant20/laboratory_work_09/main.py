import re
import sys


PATTERNS = {
    "Дата (дд.мм.гг или дд.мм.гггг)": r"(?<!\d)(?:0[1-9]|[12]\d|3[01])\.(?:0[1-9]|1[0-2])\.(?:\d{4}|\d{2})(?!\d)",
    "Время (чч.мм или чч:мм)": r"(?<!\d)(?:[01]\d|2[0-3])[.:][0-5]\d(?!\d)",
    "Целое число": r"(?<![\w.])[+-]?\d+(?![\w.])",
    "Вещественное число": r"(?<![\w.])[+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+)(?![\w.])",
    "Натуральные числа": r"(?<!\d)[1-9]\d*(?!\d)",
    "Прописные фрагменты": r"[A-ZА-ЯЁ]+",
    "Слово с русской буквой и далее цифрой": r"\b\w*[А-Яа-яЁё]\w*\d\w*\b",
    "Слово с большой буквы": r"\b[A-ZА-ЯЁ][A-Za-zА-Яа-яЁё]*\b",
    "Слово с гласной": r"\b[AEIOUYaeiouyАЕЁИОУЫЭЮЯаеёиоуыэюя][A-Za-zА-Яа-яЁё]*\b",
}


def find_all(text):
    return {title:re.findall(pattern,text) for title,pattern in PATTERNS.items()}


def test():
    cases=[
        ("12.03.24 31.12.2026 32.13.24",["12.03.24","31.12.2026"]),
        ("00:00 14.58 23:59 25:00",["00:00","14.58","23:59"]),
        ("-12 +7 0 3.14 abc42",["-12","+7","0"]),
        ("-.5 +3,14 7 2.",["-.5","+3,14","7","2."]),
        ("a12b 7x 0 z35",["12","7","35"]),
        ("аааБББввв ABc Ёж",["БББ","AB","Ё"]),
        ("дом12 x7 Я2 тест",["дом12","Я2"]),
        ("Москва Alpha ёлка мир",["Москва","Alpha"]),
        ("Астра ель Orange кот",["Астра","ель","Orange"]),
    ]
    for (name,pattern),(s,expected) in zip(PATTERNS.items(),cases):
        actual=re.findall(pattern,s)
        assert actual==expected,(name,actual,expected)
        print(f"{name}\n  Вход: {s}\n  Найдено: {actual}; OK")


if __name__=="__main__":
    if "--test" in sys.argv: test()
    else:
        text=input("Введите текст: ")
        for name,result in find_all(text).items(): print(f"{name}: {result}")
