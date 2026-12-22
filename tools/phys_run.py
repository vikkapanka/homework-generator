import os, re, sys, json, subprocess, time
os.environ["HW_OUT"]="/home/claude/work/outp"
import cropo
from PIL import Image
cropo.TOPLIM=8; cropo.FIRSTY=0; cropo.STOP=True; cropo.BELOW_K=60; cropo.HIDE_MARKER=True
cropo.MARK=re.compile(r"^(\d+)\.\s+Линия\s+\d+")
ROOT="/home/claude/srcf/физика егэ"
SEC=["Кинематика","Динамика","МКТ","Электродинамика и магнетизм","Оптика","Атомная физика","Методы научного познания"]
files=[(s,f) for s in SEC for f in sorted(os.listdir(f"{ROOT}/{s}"))]
SITE="/home/claude/site"; PART="/home/claude/work/phys"; os.makedirs(PART,exist_ok=True)
def parse(p):
    t=subprocess.run(["pdftotext","-layout",p,"-"],capture_output=True,text=True).stdout
    m0=re.search(r"№\s*п/|Ответы на\s+задания",t)
    i=m0.start() if m0 else -1
    body=t if i<0 else t[:i]; tail="" if i<0 else t[i:]
    marks=dict((int(a),int(b)) for a,b in re.findall(r"^\s*(\d+)\.\s+Линия\s+(\d+)",body,re.M))
    ans={}; exp=1; buf=[]
    L=tail.split("\n"); j=0
    while j<len(L):
        l=L[j]
        m=re.match(r"^\s*(\d+)\s+(\S.*?)\s*$",l); m2=re.match(r"^\s*(\d+)\s*$",l)
        if "Источник" in l or "neofamily" in l: pass
        elif m and int(m.group(1))==exp:
            ans[exp]=re.sub(r"\s+"," ",m.group(2)); exp+=1; buf=[]
        elif m2 and int(m2.group(1))==exp and exp>1 and buf:
            nxt=L[j+1].strip() if j+1<len(L) else ""
            ans[exp]=re.sub(r"\s+"," "," ".join(buf+[nxt])); exp+=1; buf=[]; j+=1
        elif l.strip() and not re.match(r"^\s*(№|Ответ|п\s*$|\x0c)",l): buf.append(l.strip())
        j+=1
    return marks,ans
if __name__=="__main__":
    a=int(sys.argv[1]); b=int(sys.argv[2]); budget=float(sys.argv[3]) if len(sys.argv)>3 else 250
    t0=time.time()
    for idx in range(a,min(b,len(files))):
        s,f=files[idx]; out=f"{PART}/{idx:02d}.json"
        if os.path.exists(out): continue
        if time.time()-t0>budget: print("budget stop at",idx); break
        p=f"{ROOT}/{s}/{f}"
        marks,ans=parse(p)
        info,ids=cropo.process(f"{idx:02d}",None,p)
        D=f"{SITE}/bank/ege_phys/{idx:02d}"; os.makedirs(D,exist_ok=True)
        probs=[]
        for pid in sorted(info,key=int):
            i=info[pid]; im=Image.open(i["file"]); fn=f"{int(pid):04d}.webp"
            im.save(f"{D}/{fn}","WEBP",quality=85,method=2); w,h=im.size; os.remove(i["file"])
            k=int(pid)
            probs.append({"k":k,"ln":marks.get(k),"w":round(w/2.4),"h":round(h/2.4),"img":f"bank/ege_phys/{idx:02d}/{fn}","a":ans.get(k)})
        json.dump({"idx":idx,"sec":s,"file":f,"n_marks":len(marks),"n_ans":len(ans),"found":len(ids),"problems":probs},open(out,"w"),ensure_ascii=False)
        print(idx,s,f[:40],"found",len(ids),"marks",len(marks),"ans",len(ans),round(time.time()-t0))
