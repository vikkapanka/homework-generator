import subprocess, re
V=r"([–−\-]?\d+(?:\s\d{3}(?!\d))*(?:,\d+)?)(?=\s*(?:$|\d+(?:\.\d+)?[абвгдеАБВAB]?\)|[абвгдеАБВAB]\)))"
L="[абвгдеАБВAB]"
TOK=re.compile(r"(\d+)\.(\d+)\)\s+"+V+r"|(\d+)\)\s+("+L+r")\)\s+"+V+r"|(\d+)("+L+r")\)\s+"+V+r"|(?<![\w])("+L+r")\)\s+"+V+r"|(\d+)\)\s+"+V)
def clean(v): return v.replace("–","-").replace("−","-").replace(" ","")
def lines_of(path):
    t=subprocess.run(["pdftotext","-layout",path,"-"],capture_output=True,text=True).stdout
    return [l for l in t.split("\n") if "Ширяева" not in l]
def title(path):
    for l in lines_of(path):
        m=re.match(r"\s*[\d\-]+\.\s+(.+)",l)
        if m: return m.group(1).strip()
def is_zad(path): return any(re.match(r"\s*Задание\s+\d+\.",l) for l in lines_of(path))
def parse(path):
    lines=lines_of(path); zad=is_zad(path)
    A={}; off=0; cur=None; last=None; lastsub=None
    def put(pid,lab,val):
        A.setdefault(str(off+int(pid)),{})[lab]=clean(val)
    for l in lines:
        if "Блок 2" in l and off==0: off=1000; cur=None; last=None; continue
        mm=list(re.finditer(r"Задание\s+(\d+)\.\s*([–−\-]?\d+(?:,\d+)?)(?=\s|$)",l))
        if len(mm)>=1 and not re.search(r"\d\)",l):
            for x in mm: put(x.group(1),"1",x.group(2)); cur=x.group(1); last=cur
            continue
        m=re.match(r"\s*Задание\s+(\d+)\.\s*(.*)",l)
        rest=l
        if m:
            cur=m.group(1); last=cur; lastsub=None; A.setdefault(str(off+int(cur)),{})
            rest=m.group(2)
            if re.fullmatch(r"[–−\-]?\d+(?:\s\d{3}(?!\d))*(?:,\d+)?",rest.strip()):
                put(cur,"1",rest.strip()); continue
        if zad and cur and not A.get(str(off+int(cur))) and re.fullmatch(r"[–−\-]?\d+(?:\s\d{3}(?!\d))*(?:,\d+)?",l.strip()):
            put(cur,"1",l.strip()); continue
        for t in TOK.finditer(rest):
            g=t.groups()
            if g[0]:
                if zad and cur: put(cur,f"{g[0]}.{g[1]}",g[2]); last=cur
                else: put(g[0],g[1],g[2]); last=g[0]
            elif g[3]:
                if zad and cur: put(cur,g[3]+g[4],g[5]); last=cur; lastsub=g[3]
                else: put(g[3],g[4],g[5]); last=g[3]
            elif g[6]:
                put(g[6],g[7],g[8]); last=g[6]
            elif g[9]:
                lab=(lastsub or "")+g[9] if zad else g[9]
                if last is not None: put(last,lab,g[10])
            else:
                if zad and cur: put(cur,g[11],g[12]); last=cur
                else: put(g[11],"1",g[12]); last=g[11]
    # drop suspicious: pure-numeric labels not contiguous from 1
    for pid in list(A):
        labs=list(A[pid])
        if not labs: del A[pid]; continue
        if all(re.fullmatch(r"\d+",x) for x in labs):
            ns=sorted(int(x) for x in labs)
            if ns!=list(range(1,len(ns)+1)): del A[pid]
    return A
def keyf(k):
    m=re.match(r"(\d*)(.*)",k); return (int(m.group(1) or 0),m.group(2))
