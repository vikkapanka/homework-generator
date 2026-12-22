import subprocess, re, glob, seg, json
VAL=r"([–−\-]?\d+(?:,\d+)?)"
def norm(v): return v.replace("–","-").replace("−","-")
def parse(n):
    f=glob.glob(f"{seg.SRC}/*№{n} (прим_отв).pdf")[0]
    txt=subprocess.run(["pdftotext","-layout",f,"-"],capture_output=True,text=True).stdout
    lines=[l for l in txt.split("\n") if "Ширяева" not in l]
    A={}  # id -> {label: value}
    order=[]
    cur=None
    for l in lines:
        m=re.match(r"\s*Задание\s+(\d+)\.\s*(.*)",l)
        if m:
            cur=m.group(1); rest=m.group(2).strip()
            if re.fullmatch(VAL,rest):
                A.setdefault(cur,{})["1"]=norm(rest)
            continue
        for m in re.finditer(r"(\d+)([аб])?\)\s+"+VAL+r"(?=\s|$)",l):
            num,lab,val=m.group(1),m.group(2),norm(m.group(3))
            if cur is not None and n in("06","07"):
                A.setdefault(cur,{})[num]=val       # sub-index within Задание
            else:
                A.setdefault(num,{})
                if lab is None: lab="1"
                if lab in A[num] and n=="01" and num=="37": num="32"; A.setdefault(num,{})
                A[num][lab]=val
    return A
if __name__=="__main__":
    for n in ["%02d"%i for i in range(1,13)]:
        A=parse(n)
        ids=sorted(A,key=int)
        gaps=[i for i in range(1,int(ids[-1])+1) if str(i) not in A]
        print(n,len(ids),"last",ids[-1],"gaps",gaps,"multi",{k:v for k,v in A.items() if len(v)>1})
