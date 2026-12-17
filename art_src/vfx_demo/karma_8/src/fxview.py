import sys, glob
from PIL import Image, ImageDraw
def strip(name, root="fxr", n=10, h=200):
    fs=sorted(glob.glob(f"{root}/{name}/frames/*.png"))
    ims=[Image.open(f).convert("RGBA") for f in fs]
    bb=None
    for im in ims:
        b=im.split()[3].point(lambda a:255 if a>40 else 0).getbbox()
        if b: bb=b if bb is None else (min(bb[0],b[0]),min(bb[1],b[1]),max(bb[2],b[2]),max(bb[3],b[3]))
    if bb is None: return None
    k=min(n,len(ims)); pick=[ims[int(i*(len(ims)-1)/max(1,k-1))] for i in range(k)]
    cw=bb[2]-bb[0]; ch=bb[3]-bb[1]; sc=max(1,min(6,int(h/ max(ch,1))))
    sc=min(sc, max(1,int(260/cw)))
    row=Image.new("RGB",(k*(cw*sc+4),ch*sc+18),(34,38,52))
    for i,im in enumerate(pick):
        c=im.crop(bb); bg=Image.new("RGBA",c.size,(34,38,52,255)); bg.alpha_composite(c)
        row.paste(bg.convert("RGB").resize((cw*sc,ch*sc),Image.NEAREST),(i*(cw*sc+4),18))
    ImageDraw.Draw(row).text((4,3),f"{name}  {len(ims)}f crop {cw}x{ch} x{sc}",fill=(255,235,120))
    return row
if __name__=="__main__":
    root=sys.argv[1]; names=sys.argv[2].split(","); out=sys.argv[3]
    rows=[r for r in (strip(n,root) for n in names) if r]
    W=max(r.width for r in rows); H=sum(r.height for r in rows)
    o=Image.new("RGB",(W,H),(20,20,26)); y=0
    for r in rows: o.paste(r,(0,y)); y+=r.height
    o.save(out); print(o.size)
