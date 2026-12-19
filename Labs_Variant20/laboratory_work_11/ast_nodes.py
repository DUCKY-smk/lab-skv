class Node:
    def __init__(self,kind,**attrs):
        self.kind=kind
        self.__dict__.update(attrs)

    def __repr__(self):
        return f"{self.kind}({', '.join(f'{k}={v!r}' for k,v in vars(self).items() if k!='kind')})"


def dump(node,indent=0):
    lines=[]
    def visit(value,depth,label=""):
        pad="  "*depth
        if isinstance(value,Node):
            lines.append(f"{pad}{label}{value.kind}")
            for k,v in vars(value).items():
                if k!="kind": visit(v,depth+1,k+": ")
        elif isinstance(value,list):
            lines.append(f"{pad}{label}[{len(value)}]")
            for item in value: visit(item,depth+1)
        else: lines.append(f"{pad}{label}{value!r}")
    visit(node,indent)
    return "\n".join(lines)
