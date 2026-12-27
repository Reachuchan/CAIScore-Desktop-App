import csv
import os
import subprocess
import sys
import tempfile
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
import shutil


def detect_rscript(base_dir: Path):
    bundled = [
        base_dir / "runtime" / "R" / "bin" / "Rscript.exe",
        base_dir / "runtime" / "R" / "bin" / "x64" / "Rscript.exe",
        base_dir / "runtime" / "R" / "bin" / "Rscript",
        base_dir / "R" / "bin" / "Rscript",
    ]
    for p in bundled:
        if p.exists():
            return str(p)

    candidates = [


        r"C:\Program Files\R\R-4.3.1\bin\Rscript.exe",
        r"C:\Program Files\R\R-4.3.1\bin\x64\Rscript.exe",
        "/Library/Frameworks/R.framework/Resources/bin/Rscript",
        "/usr/local/bin/Rscript",
        "/opt/homebrew/bin/Rscript",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    # Fallback to system PATH Rscript only if it really exists in PATH
    which_r = shutil.which("Rscript")
    if which_r:
        return which_r
    return None


def run_prediction(rscript, folder, expression, age, stage, output):
    # Keep non-ASCII Windows paths out of Rscript's command-line conversion.
    env = os.environ.copy()
    if os.name == "nt":
        for key in list(env):
            if (key == "LANG" or key.startswith("LC_")) and env[key].lower() in ("c.utf-8", "c.utf8"):
                del env[key]
    def path_arg(path):
        value = str(Path(path).absolute())
        return "utf8hex:" + value.encode("utf-8").hex() if os.name == "nt" else value
    return subprocess.run(
        [rscript, "--vanilla", "caiscore_predict_cli.R", ".", path_arg(expression),
         str(age), stage, path_arg(output)],
        cwd=str(folder), env=env, capture_output=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


import threading
import queue

BG, WHITE, INK, MUTED, WINE, TINT, LINE = "#f7f6f5", "#ffffff", "#292431", "#6b6978", "#972447", "#fff4f6", "#e9e3e6"
FONT = "Microsoft YaHei UI" if os.name == "nt" else "PingFang SC"

def font(size, bold=False):
    return (FONT, -size, "bold" if bold else "normal")

def panel(c, x, y, w, h, r, fill, outline=""):
    r=r*1.55
    return c.create_polygon(x+r,y, x+w-r,y, x+w,y, x+w,y+r, x+w,y+h-r, x+w,y+h, x+w-r,y+h,
                            x+r,y+h, x,y+h, x,y+h-r, x,y+r, x,y, smooth=True, splinesteps=20,
                            fill=fill, outline=outline)

class Action(tk.Canvas):
    def __init__(self, host, command, width, height=32, kind="link", size=14):
        super().__init__(host, bg=WHITE, width=width, height=height, highlightthickness=0, takefocus=True)
        self.command, self.kind, self.size = command, kind, size
        self.active = self.hover = False
        self.enabled = True
        self.caption = self.subtitle = ""
        for event in ("<Configure>", "<Enter>", "<Leave>", "<FocusIn>", "<FocusOut>"):
            self.bind(event, self.paint)
        for event in ("<Button-1>", "<Return>", "<space>"):
            self.bind(event, lambda e: self.invoke())
    def invoke(self):
        if self.enabled:
            self.command()
    def paint(self, event=None):
        if event and event.type in (tk.EventType.Enter, tk.EventType.Leave):
            self.hover = event.type == tk.EventType.Enter
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 3: return
        self.configure(cursor="hand2" if self.enabled else "arrow", takefocus=self.enabled)
        fill, fg, border = WHITE, WINE, ""
        if self.kind == "primary":
            fill, fg = WINE, WHITE
        elif self.kind == "stage":
            fill, fg, border = (TINT, WINE, WINE) if self.active else (WHITE, INK, LINE)
        elif self.kind == "file":
            fill, border = "#fdf8f9", "#d8a9b6"
        elif self.kind == "soft":
            fill, border = TINT, "#ecd6dd"
        if not self.enabled:
            fill, fg, border = "#f4f2f3", "#8c8490", ""
        elif self.hover:
            fill = "#751637" if self.kind == "primary" else "#fae8ee"
        if self.focus_get() == self: border = INK
        panel(self,1,1,w-2,h-2,10,fill,border)
        self.create_text(w/2,h/2-(11 if self.subtitle else 0),text=self.caption,font=font(self.size,True),fill=fg)
        if self.subtitle:
            self.create_text(w/2,h/2+13,text=self.subtitle,font=font(12),fill=MUTED)

class Card(tk.Canvas):
    def __init__(self, host):
        super().__init__(host, bg=BG, highlightthickness=0, width=1,height=1)
        self.inner = tk.Frame(self,bg=WHITE)
        self.content = self.create_window(18,10,anchor="nw",window=self.inner)
        self.bind("<Configure>",self.draw)
    def draw(self,e):
        self.delete("box")
        self.addtag_withtag("box",panel(self,1,1,e.width-2,e.height-2,18,WHITE,LINE))
        self.tag_lower("box")
        self.itemconfigure(self.content,width=max(1,e.width-36),height=max(1,e.height-20))

class CAIScoreApp:
    def __init__(self, root):
        self.root = root
        self.exe_dir = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
        self.base_dir = Path(sys._MEIPASS) if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS") else Path(__file__).resolve().parent
        self.rows = []
        self.lang = "zh"
        self.rscript = detect_rscript(self.exe_dir)

        self._set_icon()
        root.configure(bg=BG)
        root.minsize(940,660)
        root.geometry("%dx%d" % (min(1220,root.winfo_screenwidth()-50),min(866,root.winfo_screenheight()-88)))
        self.file_var, self.age_var, self.stage_var = [tk.StringVar(value=v) for v in ("","","")]
        self.status_var = tk.StringVar()
        self.busy = False
        self.events = queue.Queue()
        self.labels = []
        self.art = tk.PhotoImage(file=str(self.base_dir/"assets/hero.png"))
        self.brand = tk.PhotoImage(file=str(self.base_dir/"assets/brand.png"))
        self.build()
        for var in (self.age_var,self.stage_var,self.file_var):
            var.trace_add("write", self.changed)
        self.refresh()

    def label(self, host, zh, en, size=14, color=INK, bold=False):
        lab=tk.Label(host,bg=host.cget("bg"),fg=color,font=font(size,bold),bd=0,anchor="w")
        self.labels.append((lab,zh,en))
        return lab

    def button(self, host, zh, en, command, *args):
        b=Action(host,command,*args)
        self.labels.append((b,zh,en))
        return b

    def build(self):
        head=tk.Frame(self.root,bg=WHITE,height=58)
        head.pack(fill="x")
        head.pack_propagate(False)
        tk.Label(head,image=self.brand,bd=0,bg=WHITE).pack(side="left",padx=(26,20))
        tk.Frame(head,width=1,bg=LINE).pack(side="left",fill="y",pady=17)
        self.label(head,"桌面版   v1.1.0","Desktop   v1.1.0",13,MUTED).pack(side="left",padx=18)
        self.lang_btn=self.button(head,"English","中文",self.toggle_lang,84,32,"soft",13)
        self.lang_btn.pack(side="right",padx=(6,26))
        self.button(head,"使用指南","User guide",self.guide,98).pack(side="right")
        self.label(head,"●  本地计算","●  Local processing",13,"#237366").pack(side="right",padx=12)
        self.label(self.root,"仅供研究。分层结果不能直接判断免疫治疗获益，也不能作为个体治疗决策的依据。",
                   "Research use only. Stratification cannot establish immunotherapy benefit or guide individual treatment.",12,MUTED).pack(side="bottom",pady=7)
        main=tk.Frame(self.root,bg=BG)
        main.pack(fill="both",expand=True,padx=22,pady=(12,0))
        main.columnconfigure(0,minsize=358,weight=1)
        main.columnconfigure(1,minsize=510,weight=3)
        main.rowconfigure(1,minsize=350,weight=2)
        main.rowconfigure(2,minsize=118,weight=3)
        self.hero=tk.Canvas(main,height=146,bg=BG,bd=0,highlightthickness=0)
        self.hero.grid(row=0,column=0,columnspan=2,sticky="ew",pady=(0,12))
        self.hero.bind("<Configure>",self.draw_header)
        self.root.bind("<Configure>",self.resize,add="+")
        left,right,table=[Card(main) for _ in range(3)]
        left.grid(row=1,column=0,sticky="nsew",padx=(0,7))
        right.grid(row=1,column=1,sticky="nsew",padx=(7,0))
        table.grid(row=2,column=0,columnspan=2,sticky="nsew",pady=(12,0))
        form,report,data=left.inner,right.inner,table.inner
        def line(host):
            f=tk.Frame(host,bg=WHITE)
            f.pack(fill="x")
            return f
        f=line(form)
        self.label(f,"输入参数","Input parameters",18,INK,True).pack(side="left")
        self.reset_btn=self.button(f,"重置","Reset",self.reset,60,30,"link",13)
        self.reset_btn.pack(side="right")
        tk.Frame(form,bg=LINE,height=1).pack(fill="x",pady=(6,10))
        self.label(form,"基因表达矩阵","Expression matrix",14,INK,True).pack(anchor="w")
        self.file_btn=Action(form,self.pick_file,220,68,"file",15)
        self.file_btn.pack(fill="both",pady=(6,1),expand=True)
        f=line(form)
        self.example_btn=self.button(f,"载入示例","Load example",self.use_sample_file,113,29,"link",13)
        self.example_btn.pack(side="left")
        self.button(f,"保存示例","Save example",self.download_sample_file,115,29,"link",13).pack(side="right")
        f=line(form)
        self.label(f,"年龄（岁）","Age (years)",13,INK,True).pack(side="left",pady=(8,4))
        self.label(f,"TNM 分期","TNM stage",13,INK,True).place(x=104,y=8)
        f=line(form)
        age_frame=tk.Frame(f,bg=LINE,padx=1,pady=1)
        age_frame.pack(side="left",padx=(0,12))
        self.age=tk.Entry(age_frame,textvariable=self.age_var,font=font(16),fg=INK,bg=WHITE,
                          relief="flat",width=9,justify="center",highlightthickness=0)
        self.age.pack(ipady=5)
        self.stages={}
        for n in ("I","II","III","IV"):
            val="Stage "+n
            b=self.button(f,n,n,lambda v=val:self.stage_var.set(v),40,35,"stage",14)
            self.stages[val]=b
            b.pack(side="left",expand=True,fill="x",padx=2)
        self.run_btn=Action(form,self.run_predict,200,43,"primary",16)
        self.run_btn.pack(fill="x",pady=(12,4),expand=True)
        tk.Label(form,bg=WHITE,fg=MUTED,textvariable=self.status_var,font=font(12)).pack()
        self.inputs=[self.reset_btn,self.example_btn,self.file_btn,self.run_btn,*self.stages.values()]
        f=line(report)
        self.label(f,"预测结果","Prediction Results",18,INK,True).pack(side="left")
        self.selected=tk.Label(f,bg=TINT,fg=WINE,font=font(13,True),padx=9,pady=4)
        self.selected.pack(side="right")
        tk.Frame(report,bg=LINE,height=1).pack(fill="x",pady=(8,4))
        self.chart=tk.Canvas(report,highlightthickness=0,bg=WHITE,width=1,height=1)
        self.chart.pack(fill="both",expand=True)
        self.chart.bind("<Configure>",self.draw_chart)
        self.progress=ttk.Progressbar(report,mode="indeterminate",style="Wine.Horizontal.TProgressbar")
        f=line(data)
        self.label(f,"样本明细","Sample details",17,INK,True).pack(side="left")
        self.count=tk.Label(f,bg=WHITE,fg=MUTED,font=font(12))
        self.count.pack(side="left",padx=12)
        self.save_btn=self.button(f,"导出 CSV","Export CSV",self.export_csv,110,30,"soft",13)
        self.save_btn.pack(side="right")
        style=ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("Wine.Horizontal.TProgressbar",background=WINE,troughcolor=TINT,borderwidth=0,thickness=4)
        style.configure("Treeview",rowheight=30,font=font(13),foreground=INK,background=WHITE,
                        fieldbackground=WHITE,borderwidth=0,lightcolor=WHITE,darkcolor=WHITE)
        style.configure("Treeview.Heading",font=font(12,True),background="#f6f3f4",foreground=MUTED,relief="flat",padding=5)
        style.map("Treeview",background=[("selected","#fbeaf0")],foreground=[("selected",WINE)])
        self.columns=["SampleID","CAIScore","Age","Stage","Total_Points","Potential_Immune_Escape_Stratum"]+[f"OS_{n}_Year" for n in range(1,6)]
        box=tk.Frame(data,bg=WHITE)
        box.pack(fill="both",expand=True,pady=(6,0))
        self.tree=ttk.Treeview(box,columns=self.columns,show="headings",selectmode="browse",height=1)
        for col,sz in zip(self.columns,[113,80,48,71,78,161]+[65]*5):
            self.tree.column(col,width=sz,minwidth=sz,anchor="center")
        x=ttk.Scrollbar(box,orient="horizontal",command=self.tree.xview)
        y=ttk.Scrollbar(box,orient="vertical",command=self.tree.yview)
        def scroll(bar, lo, hi):
            if float(lo)<=0 and float(hi)>=1: bar.grid_remove()
            else: bar.grid()
            bar.set(lo,hi)
        self.tree.configure(xscrollcommand=lambda a,b:scroll(x,a,b),yscrollcommand=lambda a,b:scroll(y,a,b))
        box.columnconfigure(0,weight=1)
        box.rowconfigure(0,weight=1)
        self.tree.grid(row=0,column=0,sticky="nsew")
        x.grid(row=1,column=0,sticky="ew")
        y.grid(row=0,column=1,sticky="ns")
        self.tree.bind("<<TreeviewSelect>>",self.draw_chart)
        self.age.bind("<Return>",lambda e:self.run_btn.invoke())

    def resize(self,event):
        if event.widget is self.root:
            h=event.height
            self.hero.configure(height=146 if h>=805 else (104 if h>=750 else 46))

    def draw_header(self,event=None):
        c=self.hero
        w,h=c.winfo_width(),c.winfo_height()
        if w<20:return
        c.delete("all")
        panel(c,0,0,w-120,h,16,"#471128")
        c.create_image(w,h/2,image=self.art,anchor="e")
        if h<100:
            panel(c,0,0,w,h,14,"#471128")
            c.create_text(w-25,h/2,text=self.t("18  基因特征","18-GENE SIGNATURE"),anchor="e",fill="#ffc4bf",font=font(13,True))
        if h>=100:
            c.create_text(27,h/2-31,text=self.t("18  基因特征","18-GENE SIGNATURE"),anchor="w",fill="#ffc4bf",font=font(12,True))
            c.create_text(27,h/2+33,text=self.t("结合基因表达谱、年龄和 TNM 分期，估计 1 至 5 年的总体生存概率。",
                "Estimate 1–5 year overall survival from expression, age and TNM stage."),anchor="w",fill="#f8dce5",font=font(14))
        c.create_text(26,h/2,text=self.t("肝细胞癌预后评估","HCC Prognosis Calculator"),anchor="w",fill=WHITE,font=font(28 if h>=100 else 21,True))

    def _set_icon(self):
        ico_candidates = [
            self.exe_dir / "assets" / "liver_icon.ico",
            self.base_dir / "assets" / "liver_icon.ico",
        ]
        png_candidates = [
            self.exe_dir / "assets" / "liver_icon.png",
            self.base_dir / "assets" / "liver_icon.png",
        ]
        for p in ico_candidates:
            if p.exists():
                try:
                    self.root.iconbitmap(str(p))
                    return
                except Exception:
                    pass
        for p in png_candidates:
            if p.exists():
                try:
                    self._icon_photo = tk.PhotoImage(file=str(p))
                    self.root.iconphoto(True, self._icon_photo)
                    return
                except Exception:
                    pass

    def t(self, zh, en):
        return zh if self.lang == "zh" else en

    def guide(self):
        messagebox.showinfo(self.t("使用指南","User guide"), self.t(
            "选择以制表符分隔的 TXT 或 TSV。首列为基因符号，其余各列为样本，首行使用唯一的样本名。可先保存示例查看格式。\n\n批量预测时，同一文件中的样本共用年龄和 TNM 分期。点击样本行查看 1 至 5 年总体生存概率。导出 CSV 包含所有样本。\n\n潜在免疫逃逸评分分层采用未舍入的 CAIScore > 2.3 和列线图总分 > 100。两项均满足为高，仅一项为中，均不满足为低。该分层仅供探索性研究。",
            "Use tab-delimited TXT or TSV. Place gene symbols in the first column and give each sample a unique column heading. Save the example to inspect the format.\n\nAll samples in a file share the same age and TNM stage. Select a row for annual overall survival estimates. CSV export includes every row.\n\nScore-Based Stratification of Potential Immune Escape uses unrounded CAIScore > 2.3 and nomogram points > 100. Both criteria give High, one gives Medium and neither gives Low. This classification is exploratory."))
    def toggle_lang(self):
        self.lang=self.t("en","zh")
        self.refresh()
    def changed(self,*args):
        if self.rows:
            self.rows=[]
            self.tree.delete(*self.tree.get_children())
        self.refresh()
    def reset(self):
        self.file_var.set("")
        self.age_var.set("")
        self.stage_var.set("")
    def use_sample_file(self):
        file=self._find_sample_expr()
        if not file:
            messagebox.showerror("CAIScore",self.t("找不到示例。","Example missing."))
            return
        self.age_var.set("21")
        self.stage_var.set("Stage II")
        self.file_var.set(str(file))

    def refresh(self):
        self.root.title(self.t("CAIScore 肝癌预后评估","CAIScore Liver Cancer Prognosis Assessment"))
        name=Path(self.file_var.get()).name
        self.file_btn.caption=("＋  "+self.t("选择表达矩阵","Choose expression file")) if not name else (name if len(name)<23 else name[:12]+"…"+name[-9:])
        self.file_btn.subtitle=self.t("TXT / TSV  ·  单样本或多样本","TXT / TSV  ·  Single or multiple samples") if not name else self.t("点击更换文件","Click to change file")
        self.age.configure(state="disabled" if self.busy else "normal")
        for btn in self.inputs: btn.enabled=not self.busy
        for k,b in self.stages.items(): b.active=self.stage_var.get()==k
        self.save_btn.enabled=bool(self.rows)
        self.run_btn.caption=self.t("正在计算…","Computing…") if self.busy else self.t("开始预测   →","Run prediction   →")
        for widget,zh,en in self.labels:
            if isinstance(widget,Action):
                widget.caption=self.t(zh,en)
                widget.paint()
            else: widget.configure(text=self.t(zh,en))
        self.file_btn.paint()
        self.run_btn.paint()
        self.status_var.set(self.t("同一文件中所有样本共用年龄和分期","Age and stage apply to all samples in this file."))
        headings=self.t(["样本编号","CAIScore","年龄","分期","列线图总分","潜在免疫逃逸评分分层"]+[f"{i} 年 OS" for i in range(1,6)],
                        ["Sample ID","CAIScore","Age","Stage","Points","Immune escape stratum"]+[f"OS · {i}y" for i in range(1,6)])
        for k,v in zip(self.columns,headings): self.tree.heading(k,text=v)
        self.count.configure(text=self.t(f"{len(self.rows)} 个样本",f"Samples   {len(self.rows)}") if self.rows else "")
        for i,r in enumerate(self.rows):
            values=[r[k] for k in self.columns]
            values[1]=f"{float(values[1]):.3f}"
            values[5]=self.stratum(r)
            values[6:]=[f"{float(v):.1%}" for v in values[6:]]
            if self.tree.exists(str(i)):self.tree.item(str(i),values=values)
            else:self.tree.insert("","end",iid=str(i),values=values)
        if self.rows and not self.tree.selection(): self.tree.selection_set("0")
        self.draw_header()
        self.draw_chart()

    def stratum(self,r):
        value=r["Potential_Immune_Escape_Stratum"]
        return self.t({"Low":"低","Medium":"中","High":"高"}.get(value,value),value)

    def draw_chart(self,event=None):
        c=self.chart
        w,h=c.winfo_width(),c.winfo_height()
        c.delete("all")
        if w<20 or h<20:return
        def text(x,y,s,n=13,color=MUTED,b=False,anchor="center"):
            c.create_text(x,y,text=s,font=font(n,b),fill=color,anchor=anchor)
        if not self.rows:
            self.selected.configure(text=self.t("计算中","Running") if self.busy else "",bg=TINT if self.busy else WHITE)
            x,y=w/2,h/2-37
            c.create_oval(x-33,y-33,x+33,y+33,fill=TINT,outline="")
            c.create_line(x-14,y-14,x-14,y+13,x+16,y+13,width=2,fill=WINE)
            for i,v in enumerate([14,21,10,16]):c.create_line(x-7+i*6,y+6,x-7+i*6,y+6-v,width=3,fill=WINE,capstyle="round")
            text(x,y+59,self.t("正在分析基因表达谱","Analyzing expression data") if self.busy else self.t("等待分析","Ready for analysis"),19,INK,True)
            text(x,y+90,self.t("计算完成后将自动显示结果。","Results will appear automatically.") if self.busy else self.t("填写参数或载入示例，点击「开始预测」。","Choose a file or load the example, then run prediction."),13)
            return
        idx=int((self.tree.selection() or ("0",))[0])
        r=self.rows[idx]
        name=r['SampleID']
        self.selected.configure(text=name if len(name)<25 else name[:20]+"…",bg=TINT)
        labels=["CAIScore", self.t("列线图总分","Nomogram points"),self.t("潜在免疫逃逸评分分层","Potential immune escape")]
        points=[f"{float(r['CAIScore']):.3f}",f"{float(r['Total_Points']):.2f}",self.stratum(r)]
        for i,(a,b,v) in enumerate(zip([0,.27,.59],[.27,.59,1],points)):
            x=(a+b)*w/2
            if i: c.create_line(w*a,14,w*a,61,fill=LINE)
            text(x,18,labels[i],12)
            text(x,47,v,22,WINE if i==2 else INK,True)
        c.create_line(0,74,w,74,fill=LINE)
        text(5,96,self.t("总体生存概率","Overall survival probability"),15,INK,True,"w")
        text(w-5,96,self.t("模型估计值","Model estimates"),12,MUTED,False,"e")
        left,right,top,base=90,w-38,138,h-32
        for v in (0,.25,.5,.75,1):
            y=base-v*(base-top)
            if v in (0,1): c.create_line(left,y,right,y,fill=LINE,dash=(4,4))
            text(left-10,y,f"{v:.0%}",11,MUTED,False,"e")
        data=[float(r[f"OS_{i}_Year"]) for i in range(1,6)]
        coords=[(left+(right-left)*i/4,base-v*(base-top)) for i,v in enumerate(data)]
        c.create_polygon([(left,base)]+coords+[(right,base)],fill="#fff4f6",outline="")
        for fraction in (.25,.5,.75):
            y=base-fraction*(base-top)
            c.create_line(left,y,right,y,fill=LINE,dash=(4,4))
        c.create_line(coords,width=3,fill=WINE,joinstyle="round")
        for i,((x,y),v) in enumerate(zip(coords,data),1):
            c.create_oval(x-4,y-4,x+4,y+4,fill=WHITE,outline=WINE,width=3)
            text(x,y-18,f"{v:.1%}",13,WINE,True)
            text(x,base+19,self.t(f"{i} 年",f"Year {i}"),12)

    def pick_file(self):
        path = filedialog.askopenfilename(
            title=self.t("选择表达矩阵", "Choose expression matrix"),
            filetypes=[("Text files", "*.txt *.tsv"), ("All files", "*.*")],
        )
        if path:
            self.file_var.set(path)

    def _find_sample_expr(self):
        candidates = [
            self.base_dir / "sample_data" / "test_expression.txt",
            self.exe_dir / "caiscore_source" / "test_expression.txt",
            self.exe_dir / "sample_data" / "test_expression.txt",
        ]
        for p in candidates:
            if p.exists():
                return p
        return None

    def download_sample_file(self):
        p = self._find_sample_expr()
        if not p:
            messagebox.showerror(self.t("错误", "Error"), self.t("未找到示例表达矩阵。", "Sample expression matrix not found."))
            return
        save_path = filedialog.asksaveasfilename(
            title=self.t("保存示例表达矩阵", "Save sample expression matrix"),
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="test_expression.txt",
        )
        if not save_path:
            return
        shutil.copyfile(str(p), save_path)
        self.status_var.set(self.t("示例表达矩阵已下载。", "Sample expression matrix downloaded."))
        messagebox.showinfo(self.t("完成", "Done"), self.t("示例表达矩阵已保存。", "Sample expression matrix saved."))

    def run_predict(self):
        expr_file = self.file_var.get().strip()
        if not expr_file or not os.path.exists(expr_file):
            messagebox.showerror(self.t("错误", "Error"), self.t("请选择有效表达矩阵文件。", "Please choose a valid expression matrix file."))
            return
        if not self.rscript:
            messagebox.showerror(self.t("错误", "Error"), self.t("未找到Rscript，无法运行算法。", "Rscript not found."))
            return
        try:
            age = float(self.age_var.get().strip())
            if not 0 < age <= 120:
                raise ValueError()
        except Exception:
            messagebox.showerror(self.t("错误", "Error"), self.t("请输入实际年龄（大于 0 且不超过 120 岁）。", "Enter age in years (0 < age <= 120)."))
            return
        if not (16 <= age <= 85) and not messagebox.askokcancel(
                self.t("超出训练范围","Age outside training range"),
                self.t("训练队列年龄为 16–85 岁。继续研究性计算？","Training ages were 16–85. Continue for research?")):
            return
        stage = self.stage_var.get().strip()
        if stage not in {"Stage I", "Stage II", "Stage III", "Stage IV"}:
            messagebox.showerror(self.t("错误", "Error"), self.t("Stage 必须是 I/II/III/IV。", "Stage must be I/II/III/IV."))
            return

        script_path = self.base_dir / "caiscore_predict_cli.R"
        if not script_path.exists():
            messagebox.showerror(self.t("错误", "Error"), f"Missing script: {script_path}")
            return

        if self.busy:return
        self.busy=True
        self.changed()
        self.progress.pack(side="bottom",fill="x",before=self.chart)
        self.progress.start(12)
        def calculate():
            try:
                with tempfile.TemporaryDirectory(prefix="cai_") as private:
                    out=Path(private)/"result.csv"
                    proc=run_prediction(self.rscript,self.base_dir,expr_file,age,stage,out)
                    if proc.returncode:
                        raise RuntimeError((proc.stderr or proc.stdout or b"R process failed.").decode("utf-8","replace").strip())
                    with out.open(encoding="utf-8-sig",newline="") as stream:
                        rows=list(csv.DictReader(stream))
                    if not rows or any(not set(self.columns).issubset(r) for r in rows):
                        raise ValueError("Missing prediction values.")
                self.events.put((rows,None))
            except Exception as exc:
                self.events.put(([],str(exc)))
        threading.Thread(target=calculate,daemon=True).start()
        self.root.after(75,self.poll)

    def poll(self):
        try: rows,err=self.events.get_nowait()
        except queue.Empty:
            self.root.after(75,self.poll)
            return
        self.progress.stop()
        self.progress.pack_forget()
        self.busy=False
        self.rows=rows
        self.refresh()
        if err is not None:
            self.status_var.set(self.t("预测失败，请检查输入。","Prediction failed. Check your input."))
            messagebox.showerror(self.t("错误","Error"),err)

    def export_csv(self):
        if not self.rows:
            messagebox.showwarning(self.t("提示", "Notice"), self.t("请先运行预测。", "Run prediction first."))
            return
        path = filedialog.asksaveasfilename(
            title=self.t("导出结果", "Export result"),
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
            initialfile="CAIScore_prediction_result.csv",
        )
        if not path:
            return
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.columns)
            writer.writeheader()
            for r in self.rows:
                writer.writerow({k: r.get(k, "") for k in self.columns})
        messagebox.showinfo(self.t("完成", "Done"), self.t("导出成功。", "Exported."))


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "--check-sample":
        folder = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
        here = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else folder
        r = detect_rscript(here)
        if not r:
            sys.exit(2)
        output = here / "CAIScore_sample_check.csv"
        result = run_prediction(r, folder, folder / "sample_data/test_expression.txt", 21, "Stage II", output)
        if result.returncode:
            (here / "CAIScore_sample_error.txt").write_bytes(result.stderr)
        if result.returncode:
            sys.exit(result.returncode)
        with output.open(encoding="utf-8-sig", newline="") as stream:
            sample = next(csv.DictReader(stream))
        ok = (abs(float(sample["CAIScore"])-2.54649628959469)<1e-7 and
              float(sample["Total_Points"])==78.57 and sample["Potential_Immune_Escape_Stratum"]=="Medium" and
              [float(sample[f"OS_{i}_Year"]) for i in range(1,6)]==[.909,.826,.786,.745,.687])
        sys.exit(0 if ok else 3)
    root = tk.Tk()
    CAIScoreApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

