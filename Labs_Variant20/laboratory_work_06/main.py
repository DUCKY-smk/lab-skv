from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import argparse
from lab01 import calculate
from lab04 import show as array_show
from lab05 import show as matrix_show


def process_file(mode, input_path, output_path):
    text=Path(input_path).read_text(encoding="utf-8").strip()
    with StringIO() as buffer:
        with redirect_stdout(buffer):
            if mode=="1":
                m,n=map(float,text.split())
                z1,z2=calculate(m,n)
                print(f"m={m:g}, n={n:g}\nz1={z1:.10g}\nz2={z2:.10g}")
            elif mode=="4":
                array_show(list(map(float,text.split())))
            elif mode=="5":
                matrix_show([list(map(float,line.split())) for line in text.splitlines() if line.strip()])
            else: raise ValueError("Режим должен быть 1, 4 или 5")
        result=buffer.getvalue()
    Path(output_path).write_text(result,encoding="utf-8")
    return result


def test():
    for mode in ("1","4","5"):
        result=process_file(mode,f"input_{mode}.txt",f"output_{mode}.txt")
        assert result==Path(f"output_{mode}.txt").read_text(encoding="utf-8")
        print(f"Режим {mode}:\n{result}")
    print("Файлы успешно обработаны.")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",nargs="?",choices=["1","4","5"])
    p.add_argument("input",nargs="?")
    p.add_argument("output",nargs="?")
    p.add_argument("--test",action="store_true")
    args=p.parse_args()
    try:
        if args.test: test()
        elif args.mode and args.input and args.output:
            print(process_file(args.mode,args.input,args.output))
        else: p.print_help()
    except (ValueError,OSError) as e: print("Ошибка:",e); raise SystemExit(1)
