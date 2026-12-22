import json, sys
from PIL import Image, ImageDraw
info=json.load(open(__import__("os").environ.get("HW_OUT","out")+"/info.json"))
def sheet(task, ids, name, cols=4, W=300):
    ims=[]
    for i in ids:
        im=Image.open(info[task][i]["file"]).convert("L")
        s=W/im.width if im.width>W else 1
        ims.append((i,im.resize((int(im.width*s),int(im.height*s)))))
    rows=[ims[k:k+cols] for k in range(0,len(ims),cols)]
    hs=[max(i.height for _,i in r)+16 for r in rows]
    c=Image.new("L",(cols*(W+8),sum(hs)),255); d=ImageDraw.Draw(c); y=0
    for r,h in zip(rows,hs):
        for k,(i,im) in enumerate(r):
            d.text((k*(W+8)+2,y),"#"+i,fill=0); d.rectangle([k*(W+8),y+12,k*(W+8)+im.width,y+12+im.height],outline=150)
            c.paste(im,(k*(W+8),y+14))
        y+=h
    c.save(name)
t=sys.argv[1]; ids=sorted(info[t],key=int)
a=int(sys.argv[2]) if len(sys.argv)>2 else 0; b=int(sys.argv[3]) if len(sys.argv)>3 else len(ids)
sheet(t,ids[a:b],f"sheet_{t}_{a}.png",cols=int(sys.argv[4]) if len(sys.argv)>4 else 4)
