import json,glob,re,sys
sys.path.insert(0,"/home/claude/work")
import phys_run
TITLES={2:"Соответствие величин и их значений",3:"Анализ графиков и диаграмм",6:"Выбор оптимального варианта",7:"Функции и производная: соответствие",8:"Логические утверждения",18:"Неравенства и их решения",19:"Числа и их свойства"}
ok=re.compile(r"^[\d,.\-–−% ]+(?:\s+или\s+[\d,.\-–−% ]+)*$")
def good(a): return a is not None and len(a)<=400 and bool(ok.match(a))
new=[]
for f in sorted(glob.glob("mb2/*.json")):
    d=json.load(open(f)); n=int(re.match(r"(\d+)",d["file"]).group(1))
    _,ans=phys_run.parse(d["path"]); probs=[]
    for p in d["problems"]:
        a=ans.get(p["k"]); q={"id":f"emn{n}.{p['k']}","n":p["k"],"t":0,"w":p["w"],"h":p["h"],"img":p["img"]}
        if good(a): q["a"]=[["1",a]]
        else: q["a"]=[]; q["m"]=1
        probs.append(q)
    new.append({"n":n,"title":TITLES[n],"topics":[TITLES[n]],"auto":True,"problems":probs,"nf":1})
s=open("/home/claude/site/bank/bank.js",encoding="utf-8").read()
B=json.loads(s[len("window.BANK="):].rstrip(";\n"))
tasks=[t for t in B["ege"]["subjects"]["math_base"]["tasks"] if not t.get("nf")]+new
tasks.sort(key=lambda t:t["n"])
B["ege"]["subjects"]["math_base"]["tasks"]=tasks
open("/home/claude/site/bank/bank.js","w",encoding="utf-8").write("window.BANK="+json.dumps(B,ensure_ascii=False,separators=(",",":"))+";")
print([(t["n"],len(t["problems"]),sum(1 for p in t["problems"] if p.get("m"))) for t in tasks])
