import os, sys, json, time, re
import phys_run, cropo
from PIL import Image
src,partdir,bank_rel,sec,start,budget=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],int(sys.argv[5]),float(sys.argv[6])
os.makedirs(partdir,exist_ok=True)
files=sorted(f for f in os.listdir(src) if f.lower().endswith(".pdf"))
SITE="/home/claude/site"; t0=time.time()
for j,f in enumerate(files):
    idx=start+j; out=f"{partdir}/{idx:03d}.json"
    if os.path.exists(out): continue
    if time.time()-t0>budget: print("budget stop"); break
    p=f"{src}/{f}"
    marks,ans=phys_run.parse(p)
    info,ids=cropo.process(f"nf{idx:03d}",None,p)
    D=f"{SITE}/bank/{bank_rel}/{idx:03d}"; os.makedirs(D,exist_ok=True)
    probs=[]
    for pid in sorted(info,key=int):
        i=info[pid]; im=Image.open(i["file"]); fn=f"{int(pid):04d}.webp"
        im.save(f"{D}/{fn}","WEBP",quality=85,method=2); w,h=im.size; os.remove(i["file"])
        k=int(pid); probs.append({"k":k,"ln":marks.get(k),"w":round(w/2.4),"h":round(h/2.4),"img":f"bank/{bank_rel}/{idx:03d}/{fn}","a":ans.get(k)})
    json.dump({"idx":idx,"sec":sec,"file":f,"path":p,"n_marks":len(marks),"n_ans":len(ans),"found":len(ids),"problems":probs},open(out,"w"),ensure_ascii=False)
    print(idx,f[:45],"found",len(ids),"marks",len(marks),"ans",len(ans),round(time.time()-t0))
