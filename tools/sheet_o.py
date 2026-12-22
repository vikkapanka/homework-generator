import json, sys
from PIL import Image, ImageDraw
D=json.load(open("outo/info.json"))
key=sys.argv[1]; a=int(sys.argv[2]); b=int(sys.argv[3]); cols=int(sys.argv[4]); W=int(sys.argv[5]) if len(sys.argv)>5 else 300
inf=D[key]["info"]
ids=sorted([i for i in inf if i!="_ctx"],key=int)[a:b]
if a==0 and "_ctx" in inf: ids=["_ctx"]+ids
ims=[]
for i in ids:
    im=Image.open(inf[i]["file"]).convert("L"); s=W/im.width if im.width>W else 1
    ims.append((i,im.resize((int(im.width*s),max(1,int(im.height*s))))))
rows=[ims[k:k+cols] for k in range(0,len(ims),cols)]
hs=[max(i.height for _,i in r)+16 for r in rows]
c=Image.new("L",(cols*(W+8),sum(hs)),255); d=ImageDraw.Draw(c); y=0
for r,h in zip(rows,hs):
    for k,(i,im) in enumerate(r):
        d.text((k*(W+8)+2,y),"#"+i,fill=0); c.paste(im,(k*(W+8),y+14))
    y+=h
c.save(f"so_{key}_{a}.png"); print(c.size)
