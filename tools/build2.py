import json, os, re, sys
os.environ.setdefault("HW_SRC","/home/claude/srcb/РиР_ ЕГЭбаз (01-21)")
import answers2
from PIL import Image
key,label,exam,outdir=sys.argv[1:5]
tasks_only=sys.argv[5:]
info=json.load(open(outdir+"/info.json"))
SITE="/home/claude/site"; BK=f"{SITE}/bank/{exam}_{key}"
part=f"/home/claude/work/subj_{exam}_{key}.json"
tasks=json.load(open(part)) if os.path.exists(part) else []
done={t["n"] for t in tasks}
for n in sorted(info):
    if tasks_only and n not in tasks_only: continue
    if int(n) in done: continue
    A=answers2.parse(n); title=answers2.title(n)
    os.makedirs(f"{BK}/{n}",exist_ok=True)
    topics=[];probs=[]
    for pid in sorted(info[n],key=int):
        i=info[n][pid]
        t=i["topic"]; t=re.sub(r"^[IVX]+\)\s*","",t).strip() if t else title
        if t not in topics: topics.append(t)
        im=Image.open(i["file"]); fn=f"{int(pid):03d}.webp"
        im.save(f"{BK}/{n}/{fn}","WEBP",quality=88,method=2)
        ans=A[pid]; keys=sorted(ans,key=answers2.keyf)
        probs.append({"id":f"{exam[0]}{key[0]}{key[-1]}{int(n)}.{int(pid)}","n":int(pid),"t":topics.index(t),"w":round(im.width/2.4),"h":round(im.height/2.4),
          "img":f"bank/{exam}_{key}/{n}/{fn}","a":[[k,ans[k]] for k in keys]})
    tasks.append({"n":int(n),"title":title,"topics":topics,"auto":True,"problems":probs})
    json.dump(tasks,open(part,"w"),ensure_ascii=False)
    print("done",n,len(probs))
