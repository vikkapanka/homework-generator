import os,re,subprocess,json
ROOT="/home/claude/srcf/физика егэ"
out={}
for sec in sorted(os.listdir(ROOT)):
    for f in sorted(os.listdir(f"{ROOT}/{sec}")):
        p=f"{ROOT}/{sec}/{f}"
        t=subprocess.run(["pdftotext","-layout",p,"-"],capture_output=True,text=True).stdout
        i=t.find("№ п/п")
        body=t if i<0 else t[:i]
        tail="" if i<0 else t[i:]
        marks=re.findall(r"^\s*(\d+)\.\s+Линия\s+(\d+)",body,re.M)
        ans=re.findall(r"^\s*(\d+)\s+(\S.*?)\s*$",tail,re.M)
        ans=[(a,b) for a,b in ans if "Источник" not in b and "neofamily" not in b]
        nums=[int(a) for a,_ in marks]
        seq_ok=nums==list(range(1,len(nums)+1))
        out[f"{sec}/{f}"]={"n":len(marks),"seq":seq_ok,"lines":sorted(set(int(b) for _,b in marks)),"ans":len(ans),"noans":i<0}
tot=0
for k,v in out.items():
    flag="" if v["seq"] and v["n"]==v["ans"] else "  <<<"
    tot+=v["n"]
    print(k.replace(".pdf",""),v["n"],v["ans"],v["lines"],"" if v["seq"] else "NOSEQ","NOANS" if v["noans"] else "",flag)
print("total",tot)
json.dump(out,open("/home/claude/work/phys_scan.json","w"),ensure_ascii=False)
