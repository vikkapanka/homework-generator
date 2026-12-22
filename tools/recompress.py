import os,sys,time
from PIL import Image
t0=time.time(); n=0; before=0; after=0
for root in sys.argv[2:]:
    for d,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith(".webp"): continue
            p=os.path.join(d,f)
            if os.path.exists(p+".done"): continue
            if time.time()-t0>float(sys.argv[1]): print("budget stop",n); sys.exit()
            im=Image.open(p); before+=os.path.getsize(p)
            if im.width>1000: im=im.resize((int(im.width*0.85),int(im.height*0.85)),Image.LANCZOS)
            im.save(p,"WEBP",quality=72,method=2); after+=os.path.getsize(p); n+=1
            open(p+".done","w").close()
print("done",n,before//1e6,after//1e6)
