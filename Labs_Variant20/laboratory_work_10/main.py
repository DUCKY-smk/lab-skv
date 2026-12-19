from pathlib import Path
import argparse
from lexer import tokenize,LexError


def format_table(tokens):
    result=["№   Тип     Категория       Лексема                   Стр.  Столб."]
    for i,t in enumerate(tokens,1):
        result.append(f"{i:<3} {t.kind:<7} {t.category:<15} {t.value!r:<25} {t.line:>4} {t.col:>6}")
    return "\n".join(result)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("file",nargs="?",default="example.src")
    p.add_argument("-o","--output")
    args=p.parse_args()
    try:
        result=format_table(tokenize(Path(args.file).read_text(encoding="utf-8")))
        print(result)
        if args.output: Path(args.output).write_text(result,encoding="utf-8")
    except (OSError,LexError) as e:
        print(e)
        raise SystemExit(1)


if __name__=="__main__": main()
