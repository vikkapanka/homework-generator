import pymupdf, re, glob, os, json, sys
import seg, answers2 as answers
from PIL import Image
OUT=os.environ.get("HW_OUT","/home/claude/work/out")
SCALE=2.4

import numpy as np
def bands_of(mask):
    B=[];st=None
    for i,v in enumerate(mask):
        if v and st is None: st=i
        if not v and st is not None: B.append([st,i-1]); st=None
    if st is not None: B.append([st,len(mask)-1])
    return B
def trim_slivers(im):
    a=np.array(im); ink=(a<150).any(axis=1)
    B=bands_of(ink); tr=[]
    if len(B)>=2:
        H=im.height
        last,prev=B[-1],B[-2]
        if last[1]>=H-3 and (last[1]-last[0])<0.55*(prev[1]-prev[0]) and (last[0]-prev[1])>=2 and (last[0]-prev[1])<40:
            im=im.crop((0,0,im.width,prev[1]+4)); tr.append("bottom")
        a=np.array(im); ink=(a<150).any(axis=1); B=bands_of(ink)
        first,nxt=B[0],B[1] if len(B)>1 else None
        if nxt and first[0]<=3 and (first[1]-first[0])<0.55*(nxt[1]-nxt[0]) and (nxt[0]-first[1])>=2 and (nxt[0]-first[1])<40:
            im=im.crop((0,max(0,nxt[0]-4),im.width,im.height)); tr.append("top")
    return im,tr

def page_elems(p):
    lines=[];figs=[]
    d=p.get_text("dict")
    for b in d["blocks"]:
        if b["type"]==0:
            for l in b["lines"]:
                t="".join(s["text"] for s in l["spans"]).strip()
                r=pymupdf.Rect(l["bbox"])
                if t and r.y0>38 and not (r.y0<50 and ("Ширяева" in t or "Задачник" in t or "прототип" in t)): lines.append({"r":r,"t":t})
    imgs=[pymupdf.Rect(i["bbox"]) for i in p.get_image_info() if pymupdf.Rect(i["bbox"]).y0>40 and pymupdf.Rect(i["bbox"]).width>3]
    # cluster overlapping/touching images
    cl=[]
    for r in sorted(imgs,key=lambda r:(r.y0,r.x0)):
        for c in cl:
            if r.intersects(pymupdf.Rect(c.x0-1,c.y0-1,c.x1+1,c.y1+1)):
                c.include_rect(r); break
        else: cl.append(pymupdf.Rect(r))
    # repeat merge
    ch=True
    while ch:
        ch=False
        for i in range(len(cl)):
            for j in range(i+1,len(cl)):
                if cl[i].intersects(pymupdf.Rect(cl[j].x0-1,cl[j].y0-1,cl[j].x1+1,cl[j].y1+1)):
                    cl[i]=cl[i]|cl[j]; del cl[j]; ch=True; break
            if ch: break
    figs=[{"r":c} for c in cl]
    return lines,figs
MARK=re.compile(r"^(?:Задание\s+)?(\d+)\.(?:\s|$|(?=[^\d\s]))")
HEAD=re.compile(r"^([IVX]+)\)\s+(.+)")
def process(n, ids):
    f=glob.glob(f"{seg.SRC}/*№{n} (прим).pdf")[0]
    doc=pymupdf.open(f)
    pages=[page_elems(p) for p in doc]
    # reading-ordered marker search
    allm=[]
    for pi,(lines,figs) in enumerate(pages):
        for l in sorted(lines,key=lambda l:(round(l["r"].y0/4),l["r"].x0)):
            allm.append((pi,l))
    markers={}; pos=0
    for pid in ids:
        for k in range(pos,len(allm)):
            pi,l=allm[k]
            m=MARK.match(l["t"])
            if m and int(m.group(1))==int(pid) and not (pi==0 and l["r"].y0<90):
                markers[pid]=(pi,l); pos=k+1; break
        else: print("  !! marker not found",n,pid)
    # headings
    heads=[]
    for pi,(lines,figs) in enumerate(pages):
        for l in lines:
            m=HEAD.match(l["t"])
            if m: l["head"]=True; heads.append((pi,l,m.group(1)+") "+m.group(2)))
    res={}
    for pi,(lines,figs) in enumerate(pages):
        pm=[(pid,l) for pid,(p2,l) in markers.items() if p2==pi]
        for l in lines: l["owner"]=None
        for l in lines:
            if l.get("head"): continue
            r=l["r"]; best=None
            # direct marker line
            for pid,m in pm:
                if m is l: best=(pid,-1); break
            if best is None:
                # fraction part touching marker line
                for pid,m in pm:
                    mr=m["r"]
                    if r.y0<mr.y0 and r.y1>mr.y0-12 and (r.y1>mr.y0+1 or len(l['t'])<=8) and r.x0>=mr.x0+(0 if r.y1>mr.y0+1 else 30) and r.x0<=mr.x1+(400 if r.y1>mr.y0+1 else 120) and r.y1-r.y0<24:
                        best=(pid,-0.5); break
            if best is None:
                cands=[(pid,m["r"]) for pid,m in pm if m["r"].y0<=r.y0+2 and m["r"].x0<=r.x0+8]
                if cands:
                    ymax=max(mr.y0 for pid,mr in cands)
                    near=[(abs(r.x0-mr.x0),pid) for pid,mr in cands if mr.y0>=ymax-6]
                    best=(min(near)[1],0)
            if best: l["owner"]=best[0]
        # continuation lines at top of page belong to the last problem of earlier pages
        prev=[pid for pid,(p2,l) in markers.items() if p2<pi]
        if prev and pi>0:
            lastp=max(prev,key=lambda k:(markers[k][0],markers[k][1]["r"].y0))
            firstm=min([l["r"].y0 for pid,l in pm]+[1e9])
            firsth=min([l["r"].y0 for l in lines if l.get("head")]+[1e9])
            lim=min(firstm,firsth)
            for l in lines:
                if l["owner"] is None and not l.get("head") and l["r"].y0<lim: l["owner"]=lastp
        boxes={}
        for l in lines:
            if l["owner"]:
                b=boxes.setdefault(l["owner"],pymupdf.Rect(l["r"])); b.include_rect(l["r"])
        for fg in figs:
            r=fg["r"]; cand=[]
            for pid,b in boxes.items():
                ov=min(r.y1,b.y1)-max(r.y0,b.y0)
                if ov>3:
                    gap=max(0,max(r.x0-b.x1,b.x0-r.x1))
                    cand.append((0,-ov+gap*0.01,pid))
            if not cand:
                for pid,b in boxes.items():
                    xo=min(r.x1,b.x1)-max(r.x0,b.x0)
                    if xo>0:
                        if r.y0>=b.y1-2: cost=r.y0-b.y1
                        else: cost=(b.y0-r.y1)*2.5
                        cand.append((1,cost,pid))
            if not cand:
                for pid,b in boxes.items():
                    dx=max(0,max(r.x0-b.x1,b.x0-r.x1)); dy=max(0,max(r.y0-b.y1,b.y0-r.y1))
                    cand.append((2,dx+dy,pid))
            fg["owner"]=min(cand)[2] if cand else None
        for pid in boxes:
            rect=pymupdf.Rect(boxes[pid])
            for fg in figs:
                if fg["owner"]==pid: rect.include_rect(fg["r"])
            own=[l for l in lines if l["owner"]==pid]
            ownf=[f["r"] for f in figs if f.get("owner")==pid]
            ink_bot=max([l["r"].y1-0.2*l["r"].height for l in own]+[r.y1 for r in ownf])
            ink_top=min([l["r"].y0+0.2*l["r"].height for l in own]+[r.y0 for r in ownf])
            others=[l for l in lines if l["owner"]!=pid and l["r"].x1>rect.x0 and l["r"].x0<rect.x1 and l["t"].strip()]
            ny0,ny1=rect.y0,rect.y1
            for f in others:
                h=f["r"].height
                cb=f["r"].y0+0.22*h-0.3
                if cb>=ink_bot-1.0 and cb<ny1 and cb>ink_top+4: ny1=cb
                ct=f["r"].y1-0.2*h+0.3
                if ct<=ink_top+1.0 and ct>ny0 and ct<ink_bot-4: ny0=ct
            rect=pymupdf.Rect(rect.x0,ny0,rect.x1,ny1)
            res.setdefault(pid,[]).append((pi,rect))
    # continuation (lines with owner None, not head, below header, before first marker on page>0)
    cont=[]
    for pi,(lines,figs) in enumerate(pages):
        orphan=[l for l in lines if l["owner"] is None and not l.get("head") and pi>0 and l["r"].y0<120]
        orphan_f=[f for f in figs if f.get("owner") is None and pi>0]
        if orphan or orphan_f: cont.append((pi,[l["t"][:30] for l in orphan],len(orphan_f)))
    if cont: print("  continuation/orphans:",cont)
    # topics
    topic={}
    for pid,(pi,l) in markers.items():
        cur=None
        for hp,hl,ht in heads:
            if (hp,hl["r"].y0)<=(pi,l["r"].y0+1): cur=ht
        topic[pid]=cur
    os.makedirs(f"{OUT}/{n}",exist_ok=True)
    info={}
    for pid,segs in res.items():
        imgs=[]
        for pi,rect in sorted(segs,key=lambda s:s[0]):
            rr=pymupdf.Rect(rect.x0-4,rect.y0-3,rect.x1+4,rect.y1+3)&doc[pi].rect
            pix=doc[pi].get_pixmap(matrix=pymupdf.Matrix(SCALE,SCALE),clip=rr,colorspace=pymupdf.csGRAY)
            im=Image.frombytes("L",(pix.width,pix.height),pix.samples)
            from PIL import ImageDraw
            dr=ImageDraw.Draw(im)
            def wipe(r,shrink=0.0):
                h=r.height; r2=pymupdf.Rect(r.x0,r.y0+shrink*h,r.x1,r.y1-shrink*h)&rr
                if r2.is_empty or r2.width<=0 or r2.height<=0: return
                dr.rectangle([ (r2.x0-rr.x0)*SCALE,(r2.y0-rr.y0)*SCALE,(r2.x1-rr.x0)*SCALE,(r2.y1-rr.y0)*SCALE ],fill=255)
            for l in pages[pi][0]:
                if l["owner"]!=pid: wipe(l["r"],0.12)
            for fg in pages[pi][1]:
                if fg.get("owner")!=pid: wipe(fg["r"],0.0)
            for d_ in doc[pi].get_drawings():
                q=d_["rect"]
                if (q.width<2 and q.height>12) or (q.height<2 and q.width>150) or (q.width<2 and q.height<2):
                    if any(fg.get("owner")==pid and fg["r"].intersects(q) for fg in pages[pi][1]) and not (q.width<2 and q.height>12 and q.height>60): pass
                    wipe(pymupdf.Rect(q.x0-0.8,q.y0-0.8,q.x1+0.8,q.y1+0.8))
            a_=np.array(im); ys,xs=np.where(a_<200)
            if len(ys):
                m=6
                im=im.crop((max(0,xs.min()-m),max(0,ys.min()-m),min(im.width,xs.max()+m+1),min(im.height,ys.max()+m+1)))
            for _ in range(2):
                a2=np.array(im); B=bands_of((a2<200).any(axis=1))
                if len(B)>=2 and B[0][1]-B[0][0]<=4 and B[1][0]-B[0][1]>=3:
                    im=im.crop((0,B[1][0]-6,im.width,im.height))
                a2=np.array(im); B=bands_of((a2<200).any(axis=1))
                if len(B)>=2 and B[-1][1]-B[-1][0]<=4 and B[-1][0]-B[-2][1]>=3:
                    im=im.crop((0,0,im.width,B[-2][1]+7))
            imgs.append(im)
        if len(imgs)>1:
            W=max(i.width for i in imgs);H=sum(i.height for i in imgs)
            c=Image.new("L",(W,H),255);y=0
            for i in imgs: c.paste(i,(0,y));y+=i.height
            im=c
        else: im=imgs[0]
        fn=f"{OUT}/{n}/{int(pid):03d}.png"
        im.save(fn,optimize=True)
        info[pid]={"file":fn,"size":im.size,"pages":[s[0] for s in segs],"topic":topic.get(pid),"rects":[tuple(round(v) for v in s[1]) for s in segs]}
    return info
if __name__=="__main__":
    allinfo=json.load(open(OUT+'/info.json')) if os.path.exists(OUT+'/info.json') else {}
    tasks=sys.argv[1:] or ["%02d"%i for i in range(1,13)]
    for n in tasks:
        A=answers.parse(n)
        ids=sorted(A,key=int)
        print(n,len(ids))
        allinfo[n]=process(n,ids)
    json.dump(allinfo,open(OUT+"/info.json","w"),ensure_ascii=False,indent=1)
    tot=sum(os.path.getsize(v["file"]) for t in allinfo.values() for v in t.values())
    print("total MB",tot/1e6)
