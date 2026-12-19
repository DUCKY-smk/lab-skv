from parser import parse,ParseError
from lexer import LexError


def program(body): return "программа Т { "+body+" } конец"
def first(body): return parse(program(body)).body[0]
def expr(s): return first("s = "+s+";").expr


def checks():
    cases=[]
    cases.append(("корень",lambda:parse(program("x : целое = 2+3;")).kind=="Программа"))
    cases.append(("объявления",lambda:parse(program('x : целое; y : строка = "текст";')).body[0].init is None and parse(program('y : строка = "текст";')).body[0].init.kind=="Строка"))
    cases.append(("литералы",lambda:[x.init.value for x in parse(program("a : вещ = 3.14; b : целое = 0x1F; c : целое = 0b1010; d : вещ = 1e-5;")).body]==[3.14,31,10,1e-5]))
    cases.append(("приоритет",lambda:expr("2 + x * 3").op=="+" and expr("2+x*3").r.op=="*"))
    cases.append(("левая ассоциативность",lambda:expr("1-2-3").l.op=="-"))
    cases.append(("скобки",lambda:expr("(2+3)*4").op=="*" and expr("(2+3)*4").l.op=="+"))
    cases.append(("унарные",lambda:expr("-x+!y").l.kind==expr("-x+!y").r.kind=="УнОп"))
    cases.append(("логические операции",lambda:first("если x != 3 && y>0 || 1==2 { печать; }").cond.op=="||"))
    cases.append(("если/иначе",lambda:first('если x<10 { печать(x); } иначе { печать("много"); }').els[0].kind=="Печать"))
    cases.append(("пока",lambda:first("пока i<5 { i+=1; }").body[0].op=="+="))
    cases.append(("печать",lambda:first("печать;").args==[] and first("печать(x);").args[0].kind=="Имя"))
    cases.append(("возврат",lambda:first("возврат x*2;").expr.op=="*"))
    cases.append(("составное присваивание",lambda:first("s+=1;").op=="+=" and first("s-=2;").op=="-="))
    cases.append(("escape",lambda:first('печать("привет\\n");').args[0].value=="привет\n"))
    def error(src,cls,substring,line,col):
        try: parse(src)
        except cls as exc:
            print("  "+str(exc))
            return substring in str(exc) and f"[{line}:{col}]" in str(exc)
        return False
    cases.append(("неизвестный символ",lambda:error("программа Т {\n  $\n} конец",LexError,"недопустимый",2,3)))
    cases.append(("незакрытая строка",lambda:error('программа Т {\n  s : строка = "абв; } конец',LexError,"незакрытый",2,16)))
    cases.append(("ошибка escape",lambda:error('программа Т {\n  s : строка = "а\\qб"; } конец',LexError,"escape",2,18)))
    cases.append(("нет ;",lambda:error("программа Т {\n  x : целое = 2\n} конец",ParseError,"ожидалось ;",3,1)))
    cases.append(("степень правоассоциативна",lambda:expr("2**3**2").r.op=="**"))
    cases.append(("диапазон",lambda:expr("1..5").op==".."))
    cases.append(("функция и вызов",lambda:first("функция f(a) { возврат a; }").params==["a"] and expr("f(1)").kind=="Вызов"))
    count=0
    for i,(name,fn) in enumerate(cases,1):
        try: ok=bool(fn())
        except Exception as e: print(e); ok=False
        print(f"[{i:02d}] {'PASS' if ok else 'FAIL'} {name}")
        count+=ok
    print(f"Итог: {count}/{len(cases)}")
    return count==len(cases)


if __name__=="__main__": raise SystemExit(0 if checks() else 1)
