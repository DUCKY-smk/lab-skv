from pathlib import Path
import argparse
from parser import parse,ParseError
from lexer import LexError
from ast_nodes import dump


def main():
    p=argparse.ArgumentParser()
    p.add_argument("file",nargs="?",default="example.src")
    args=p.parse_args()
    try: print(dump(parse(Path(args.file).read_text(encoding="utf-8"))))
    except (OSError,ParseError,LexError) as e:
        print(e)
        raise SystemExit(1)

if __name__=="__main__": main()
