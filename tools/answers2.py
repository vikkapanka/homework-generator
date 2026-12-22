import subprocess, re, glob, seg
V=r"([–−\-]?\d+(?:\s\d{3}(?!\d))*(?:,\d+)?)"
L="[абвгдеАБВ]"
TOK=re.compile(r"(\d+)\.(\d+)\)\s+"+V+r"|(\d+)\)\s+("+L+r")\)\s+"+V+r"|(?<![\w])("+L+r")\)\s+"+V+r"|(\d+)\)\s+"+V)
def clean(v): return v.replace("–","-").replace("−","-").replace(" ","")
def text(n):
    f=glob.glob(f"{seg.SRC}/*№{n} (прим_отв).pdf")[0]
    return subprocess.run(["pdftotext","-layout",f,"-"],capture_output=True,text=True).stdout
def title(n):
    for l in text(n).split("\n"):
        m=re.match(r"\s*\d\d\.\s+(.+)",l)
        if m: return m.group(1).strip()
def parse(n):
    lines=[l for l in text(n).split("\n") if "Ширяева" not in l]
    zad=any(re.match(r"\s*Задание\s+\d+\.",l) for l in lines)
    A={}; cur=None; last=None; lastsub=None
    for l in lines:
        m=re.match(r"\s*Задание\s+(\d+)\.\s*(.*)",l)
        if m:
            cur=m.group(1); last=cur; A.setdefault(cur,{})
            if re.fullmatch(V,m.group(2).strip()): A[cur]["1"]=clean(m.group(2).strip())
            continue
        for t in TOK.finditer(l):
            g=t.groups()
            if g[0]:                     # N.M) v
                A.setdefault(g[0],{})[g[1]]=clean(g[2]); last=g[0]
            elif g[3]:                   # N) a) v
                num,lab,val=g[3],g[4],clean(g[5])
                if zad: A.setdefault(cur,{})[num+lab]=val; last=cur; lastsub=num
                else: A.setdefault(num,{})[lab]=val; last=num
            elif g[6]:                   # a) v (continuation)
                lab=(lastsub or '')+g[6] if zad else g[6]
                A.setdefault(last,{})[lab]=clean(g[7])
            else:                        # N) v
                num,val=g[8],clean(g[9])
                if zad: A.setdefault(cur,{})[num]=val; last=cur
                else: A.setdefault(num,{})["1"]=val; last=num
    return A
def keyf(k):
    m=re.match(r"(\d*)(.*)",k); return (int(m.group(1) or 0),m.group(2))
if __name__=="__main__":
    import sys
    for n in sorted(re.search(r"№(\d+)",f).group(1) for f in glob.glob(seg.SRC+"/*(прим_отв).pdf")):
        A=parse(n); ids=sorted(A,key=int)
        gaps=[i for i in range(1,int(ids[-1])+1) if str(i) not in A]
        print(n,title(n),"|",len(ids),"last",ids[-1],"gaps",gaps,"multi",{k:dict(sorted(v.items(),key=lambda x:keyf(x[0]))) for k,v in A.items() if len(v)>1 and len(str(v))<90})
