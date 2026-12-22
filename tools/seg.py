import pymupdf, re, glob, os, json, sys
import os
SRC=os.environ.get("HW_SRC","/home/claude/src/РиР_ ЕГЭпроф (01-19)")
def items(page):
    out=[]
    d=page.get_text("dict")
    for b in d["blocks"]:
        if b["type"]==0:
            for l in b["lines"]:
                t="".join(s["text"] for s in l["spans"]).strip()
                if t: out.append((pymupdf.Rect(l["bbox"]),"t",t))
        else:
            out.append((pymupdf.Rect(b["bbox"]),"i",""))
    for dr in page.get_drawings():
        r=dr["rect"]
        if r.width>400 and r.height<2: continue
        if r.width>500 and r.height>700: continue
        out.append((pymupdf.Rect(r),"d",""))
    return [o for o in out if o[0].y0>48]
def bands(its,gap=10):
    its=sorted(its,key=lambda o:o[0].y0)
    B=[]
    for r,k,t in its:
        if B and r.y0<=B[-1]["y1"]+gap:
            B[-1]["y1"]=max(B[-1]["y1"],r.y1); B[-1]["x0"]=min(B[-1]["x0"],r.x0); B[-1]["x1"]=max(B[-1]["x1"],r.x1); B[-1]["its"].append((r,k,t))
        else:
            B.append({"y0":r.y0,"y1":r.y1,"x0":r.x0,"x1":r.x1,"its":[(r,k,t)]})
    return B
if __name__=="__main__":
    for f in sorted(glob.glob(SRC+"/*(прим).pdf")):
        n=re.search(r"№(\d+)",f).group(1)
        doc=pymupdf.open(f)
        nb=0; marks=[]
        for p in doc:
            B=bands(items(p))
            nb+=len(B)
            for b in B:
                txt=" ".join(t for r,k,t in sorted(b["its"],key=lambda o:(round(o[0].y0/3),o[0].x0)) if k=="t")
                m=re.findall(r"(?:^|\s)(?:Задание\s+)?(\d+[аб]?)[\.\)]\s",txt)
                marks.append((p.number+1,round(b["y0"]),round(b["y1"]),txt[:70]))
        print(n,"pages",len(doc),"bands",nb)
