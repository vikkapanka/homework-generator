import pymupdf, re, os, sys, json, subprocess, time
import numpy as np
from PIL import Image
SITE="/home/claude/site"; SCALE=2.4
def plines(p):
    out=[]
    for b in p.get_text("dict")["blocks"]:
        if b["type"]!=0: continue
        for ln in b["lines"]:
            t="".join(s["text"] for s in ln["spans"]).replace("\u00ad","").replace("\u200b","").strip()
            if t: out.append((pymupdf.Rect(ln["bbox"]),t))
    return sorted(out,key=lambda a:(round(a[0].y0/3),a[0].x0))
HEAD=re.compile(r"^#(\d+):\s+Задание\s+(\d+)\.\s*(.*?)\s*(?:id\s*\d+)?\s*$")
def answers(path):
    t=subprocess.run(["pdftotext","-layout",path,"-"],capture_output=True,text=True).stdout
    i=t.rfind("\nОтветы\n"); tail=t[i:] if i>=0 else ""
    L=tail.split("\n"); ans={}; cur=None; extra=[]
    def flush():
        if cur is not None and cur not in ans and len(extra)==1 and re.fullmatch(r"[\d\s,.\-–−]+",extra[0]):
            ans[cur]=re.sub(r"\s+"," ",extra[0]).strip()
    for l in L:
        m=re.match(r"^\s*#(\d+):\s+Задание\s+\d+\.\s+(.*?)\s*$",l)
        if m:
            flush(); cur=int(m.group(1)); extra=[]
            parts=re.split(r"[ \t]{2,}",m.group(2).strip())
            if len(parts)>=2: ans[cur]=re.sub(r"\s+"," ",parts[-1]).strip()
        elif l.strip() and "Хочешь больше практики" not in l and "100points" not in l and cur is not None:
            extra.append(l.strip())
    flush()
    return ans
def run(path,fi,bank_rel,part,budget_t0=None):
    d=pymupdf.open(path); P=[plines(p) for p in d]
    cut=None
    for pi,L in enumerate(P):
        for r,t in L:
            if t=="Ответы": cut=(pi,r.y0); break
        if cut: break
    hdr={};ftr={}
    for pi,L in enumerate(P):
        h=[r.y1 for r,t in L if r.y0<45 and t.startswith(("Информатика","Физика"))]
        hdr[pi]=72
        f=[r.y0 for r,t in L if t.startswith("Хочешь больше практики")]
        ftr[pi]=(min(f)-18) if f else d[pi].rect.y1-25
    marks=[]; k=1
    for pi,L in enumerate(P):
        for r,t in L:
            if cut and (pi,r.y0)>=cut: break
            m=HEAD.match(t)
            if m and int(m.group(1))==k and r.x0<120:
                marks.append((pi,r.y0,int(m.group(2)),m.group(3),r.y1)); k+=1
    ans=answers(path)
    D=f"{SITE}/bank/{bank_rel}/{fi:02d}"; os.makedirs(D,exist_ok=True)
    ends=[(a[0],a[1]) for a in marks[1:]]+[cut if cut else (len(d)-1,d[-1].rect.y1)]
    probs=[]
    for idx,((pi,y0,K,title,hy1),(pj,y1)) in enumerate(zip(marks,ends)):
        parts=[]
        for pg in range(pi,pj+1):
            top=hy1+7 if pg==pi else hdr[pg]
            bot=(y1-4) if pg==pj else ftr[pg]
            bot=min(bot,ftr[pg]) 
            if bot-top<6: continue
            rr=pymupdf.Rect(0,top,d[pg].rect.x1,bot)
            pix=d[pg].get_pixmap(matrix=pymupdf.Matrix(SCALE,SCALE),clip=rr,colorspace=pymupdf.csGRAY)
            parts.append(Image.frombytes("L",(pix.width,pix.height),pix.samples))
        if not parts: continue
        W=max(i.width for i in parts);H=sum(i.height for i in parts)
        c=Image.new("L",(W,H),255);y=0
        for i in parts: c.paste(i,(0,y)); y+=i.height
        a_=np.array(c); ys,xs=np.where(a_<215)
        if len(ys): c=c.crop((max(0,xs.min()-8),max(0,ys.min()-6),min(c.width,xs.max()+9),min(c.height,ys.max()+7)))
        fn=f"{idx+1:04d}.webp"; c.save(f"{D}/{fn}","WEBP",quality=85,method=2)
        probs.append({"k":idx+1,"K":K,"topic":title,"w":round(c.width/2.4),"h":round(c.height/2.4),"img":f"bank/{bank_rel}/{fi:02d}/{fn}","a":ans.get(idx+1)})
    json.dump({"fi":fi,"file":os.path.basename(path),"marks":len(marks),"ans":len(ans),"problems":probs},open(f"{part}/{fi:02d}.json","w"),ensure_ascii=False)
    print(fi,os.path.basename(path)[:50],"marks",len(marks),"answers",len(ans),"cut",cut)
if __name__=="__main__":
    src,part,bank_rel,fi=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
    os.makedirs(part,exist_ok=True)
    files=sorted(os.listdir(src))
    run(f"{src}/{files[fi]}",fi,bank_rel,part)
