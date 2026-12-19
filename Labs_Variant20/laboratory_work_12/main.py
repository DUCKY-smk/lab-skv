import argparse
from pathlib import Path
from parser import parse,ParseError
from lexer import LexError
from compiler import Compiler
from vm import VirtualMachine
from disasm import disasm


def run(source,listing=False):
    code,names=Compiler().compile(parse(source))
    if listing: print(disasm(code,names))
    vm=VirtualMachine(names)
    for line in vm.run(code): print(line)
    return vm


def main():
    p=argparse.ArgumentParser()
    p.add_argument("file",nargs="?")
    p.add_argument("--disasm",action="store_true")
    args=p.parse_args()
    if args.file:
        try: run(Path(args.file).read_text(encoding="utf-8"),args.disasm)
        except (OSError,ValueError,RuntimeError,ZeroDivisionError,ParseError,LexError) as e:
            print("Ошибка:",e); raise SystemExit(1)
    else:
        print("Введите оператор или полную программу в одну строку; выход — пустая строка.")
        while True:
            try: source=input(">>> ").strip()
            except EOFError: break
            if not source: break
            if not source.startswith("программа"): source="программа REPL { "+source+" } конец"
            try: run(source,args.disasm)
            except (ValueError,RuntimeError,ZeroDivisionError,ParseError,LexError) as e: print("Ошибка:",e)

if __name__=="__main__": main()
