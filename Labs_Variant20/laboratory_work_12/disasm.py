from compiler import Code


def disasm(code,names):
    reverse={i:n for n,i in names.items()}
    lines=[]
    def visit(c,depth):
        pad="  "*depth
        lines.append(pad+f"Код {c.name}, параметры: "+", ".join(reverse[i] for i in c.params))
        for i,ins in enumerate(c.instructions):
            arg="" if ins.arg is None else str(ins.arg)
            comment=""
            if ins.op in ("LOAD_VAR","STORE_VAR","DECLARE_VAR"): comment=f" ; {reverse[ins.arg]}"
            elif ins.op in ("LOAD_CONST","MAKE_FUNCTION"):
                v=c.consts[ins.arg]
                comment=f" ; функция {v.name}" if isinstance(v,Code) else f" ; {v!r}"
            lines.append(f"{pad}{i:04d}  {ins.op:<20}{arg:>5}{comment}")
        for v in c.consts:
            if isinstance(v,Code): visit(v,depth+1)
    visit(code,0)
    return "\n".join(lines)
