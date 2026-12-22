import pymupdf, re, os, sys, json, time
import numpy as np
from PIL import Image
SRC="/home/claude/srci/Инфа ОГЭ"; SITE="/home/claude/site"; PART="/home/claude/work/inf"; os.makedirs(PART,exist_ok=True)
SCALE=2.4
def plines(p):
    out=[]
    for b in p.get_text("dict")["blocks"]:
        if b["type"]!=0: continue
        for ln in b["lines"]:
            t="".join(s["text"] for s in ln["spans"]).replace("\u00ad","").strip()
            if t: out.append((pymupdf.Rect(ln["bbox"]),t))
    return out
def run(n):
    f=[x for x in os.listdir(SRC) if re.match(rf"{n}\b",x)][0]
    d=pymupdf.open(f"{SRC}/{f}")
    P=[sorted(plines(p),key=lambda a:(round(a[0].y0/3),a[0].x0)) for p in d]
    # answer table start
    cut=None
    for pi,L in enumerate(P):
        if any(t=="Ключ" and r.y0<60 for r,t in L): cut=(pi,0); break
    # markers
    marks=[]; k=1
    for pi,L in enumerate(P):
        for r,t in L:
            if cut and (pi,r.y0)>=cut: break
            m=re.match(r"^(\d+)\.(?:\s|$)",t)
            if m and int(m.group(1))==k and r.x0<80 and (len(t)>=35 or t.strip()==f"{k}."):
                marks.append((pi,r.y0)); k+=1
    # answers
    ans={}; exp=1
    if cut:
        for pi in range(cut[0],len(d)):
            items=sorted([(r.y0,r.x0,t) for r,t in P[pi] if not (pi==cut[0] and r.y0<cut[1]-3)])
            groups=[]
            for y,x,t in items:
                if groups and abs(y-groups[-1][0])<4: groups[-1][1].append((x,t))
                else: groups.append([y,[(x,t)]])
            for y,cells in groups:
                c=[t for x,t in sorted(cells)]
                if len(c)>=3 and c[0]==str(exp) and re.fullmatch(r"\d{1,7}",c[1]):
                    ans[exp]=" ".join(c[2:]); exp+=1
    # crops
    D=f"{SITE}/bank/oge_inf/{int(n):02d}"; os.makedirs(D,exist_ok=True)
    probs=[]
    ends=marks[1:]+[cut if cut else (len(d)-1,d[-1].rect.y1)]
    for idx,((pi,y0),(pj,y1)) in enumerate(zip(marks,ends)):
        parts=[]
        for pg in range(pi,pj+1):
            top=y0-4 if pg==pi else 20
            bot=y1-4 if pg==pj else d[pg].rect.y1-10
            if bot-top<6: continue
            rr=pymupdf.Rect(0,top,d[pg].rect.x1,bot)
            pix=d[pg].get_pixmap(matrix=pymupdf.Matrix(SCALE,SCALE),clip=rr,colorspace=pymupdf.csGRAY)
            parts.append(Image.frombytes("L",(pix.width,pix.height),pix.samples))
        W=max(i.width for i in parts);H=sum(i.height for i in parts)
        c=Image.new("L",(W,H),255);y=0
        for i in parts: c.paste(i,(0,y)); y+=i.height
        a_=np.array(c); ys,xs=np.where(a_<200)
        if len(ys): c=c.crop((max(0,xs.min()-8),max(0,ys.min()-6),min(c.width,xs.max()+9),min(c.height,ys.max()+7)))
        fn=f"{idx+1:04d}.webp"; c.save(f"{D}/{fn}","WEBP",quality=88,method=2)
        probs.append({"k":idx+1,"w":round(c.width/2.4),"h":round(c.height/2.4),"img":f"bank/oge_inf/{int(n):02d}/{fn}","a":ans.get(idx+1)})
    json.dump({"n":int(n),"file":f,"marks":len(marks),"ans":len(ans),"problems":probs},open(f"{PART}/{int(n):02d}.json","w"),ensure_ascii=False)
    print(n,f,"marks",len(marks),"ans",len(ans),"cut",cut)
if __name__=="__main__":
    for n in sys.argv[1:]: run(n)
