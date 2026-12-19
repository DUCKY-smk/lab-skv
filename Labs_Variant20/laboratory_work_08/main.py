import csv
import math
import sys
from datetime import date
from pathlib import Path


def read_rates(path):
    rows=[]
    with open(path,encoding="utf-8",newline="") as file:
        for row in csv.DictReader(file):
            day=date.fromisoformat(row["date"])
            value=float(row["rate"])
            if not math.isfinite(value) or value<0: raise ValueError("Курс должен быть неотрицательным")
            rows.append((day,value))
    if not rows or len(rows)>365: raise ValueError("Нужно от 1 до 365 строк")
    return rows


def chart_geometry(width,height,dates,n,values,fill_code):
    if n!=len(dates) or n!=len(values) or n<1 or any(v<0 or not math.isfinite(v) for v in values):
        raise ValueError("Некорректные данные диаграммы")
    left,right=75,max(130,width-42)
    top,bottom=70,max(110,height-100)
    maximum=max(values)
    ymax=max(1,math.ceil(maximum*1.15))
    step=(right-left)/n
    depth=min(12,step*.18)
    bars=[]
    for i,value in enumerate(values):
        x=left+(i+.16)*step
        x2=left+(i+.73)*step
        y=bottom-value/ymax*(bottom-top)
        bars.append((x,x2,y,bottom,depth,fill_code))
    return left,right,top,bottom,ymax,bars


def draw_chart(canvas,dates,n,values,fill_code="#437ca8"):
    w,h=canvas.winfo_width(),canvas.winfo_height()
    canvas.delete("all")
    left,right,top,bottom,ymax,bars=chart_geometry(w,h,dates,n,values,fill_code)
    canvas.create_text(w/2,28,text="Курс немецкой марки к рублю (учебные данные)",font=("Arial",15,"bold"))
    for k in range(6):
        value=ymax*k/5
        y=bottom-(bottom-top)*k/5
        canvas.create_line(left,y,right,y,fill="#d5dde5")
        canvas.create_text(left-8,y,text=f"{value:.2f}",anchor="e")
    canvas.create_line(left,top,left,bottom,right,bottom,width=2)
    canvas.create_text(16,(top+bottom)/2,text="Рубли за 1 DEM",angle=90)
    label_step=max(1,math.ceil(n/12))
    for i,(x,x2,y,b,d,color) in enumerate(bars):
        canvas.create_rectangle(x,y,x2,b,fill=color,outline="#294964")
        canvas.create_polygon(x,y,x+d,y-d,x2+d,y-d,x2,y,fill="#a0c4e0",outline="#294964")
        canvas.create_polygon(x2,y,x2+d,y-d,x2+d,b-d,x2,b,fill="#285575",outline="#294964")
        if i%label_step==0:
            canvas.create_text((x+x2)/2,b+6,text=dates[i].strftime("%d.%m"),angle=90,anchor="e")
        if n<=12 and (right-left)/n>=52:
            canvas.create_text((x+x2)/2,y-d-10,text=f"{values[i]:.2f}")
    canvas.create_text((left+right)/2,h-18,text="Дата")


def launch(path):
    import tkinter as tk
    from tkinter import ttk, messagebox
    root=tk.Tk()
    root.title("ЛР 8 • Вариант 20")
    root.geometry("1000x660")
    root.minsize(500,340)
    frame=ttk.Frame(root,padding=8); frame.pack(fill="x")
    data=read_rates(path)
    ttk.Label(frame,text="Число дней:").pack(side="left")
    n=tk.StringVar(value=str(len(data)))
    ttk.Entry(frame,textvariable=n,width=8).pack(side="left",padx=7)
    canvas=tk.Canvas(root,bg="white",highlightthickness=0); canvas.pack(fill="both",expand=True)
    selected=[len(data)]
    def redraw(event=None):
        rows=data[:selected[0]]
        draw_chart(canvas,[r[0] for r in rows],len(rows),[r[1] for r in rows])
    def select():
        try:
            value=int(n.get())
            if not 1<=value<=len(data): raise ValueError(f"Допустимо 1–{len(data)}")
            selected[0]=value; redraw()
        except ValueError as exc: messagebox.showerror("Ошибка",str(exc))
    ttk.Button(frame,text="Построить",command=select).pack(side="left")
    canvas.bind("<Configure>",redraw)
    root.mainloop()


def test():
    rows=read_rates(Path(__file__).with_name("rates.csv"))
    for w,h in [(1000,600),(640,400),(1920,1080)]:
        left,right,top,bottom,ymax,bars=chart_geometry(w,h,[r[0] for r in rows],len(rows),[r[1] for r in rows],"#437ca8")
        assert all(left<=x<x2<=right and top<=y<=b<=h for x,x2,y,b,d,c in bars)
        print(f"{w}×{h}: {len(bars)} столбцов, шкала 0–{ymax} руб.; OK")
    for d,v in rows: print(d.isoformat(),f"{v:.2f}")
    print("Чтение файла и расчёт геометрии проверены.")


if __name__=="__main__":
    if "--test" in sys.argv: test()
    else: launch(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name("rates.csv"))
