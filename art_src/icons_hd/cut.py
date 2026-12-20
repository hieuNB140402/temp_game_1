import numpy as np
from PIL import Image
from scipy import ndimage as nd
import os
A=np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'icon_sheet.png')).convert('RGBA')).astype(float)
BG=np.array([21,20,25.])
def cut(box,tol=16,min_area=6,holes=0,hole_tol=34):
    x0,y0,x1,y1=box; c=A[y0:y1,x0:x1,:3]
    d=np.sqrt(((c-BG)**2).sum(2)); near=d<tol
    lab,n=nd.label(near)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bgm=np.isin(lab,list(border))
    if holes:
        dark=(d<hole_tol)&~bgm
        hl,hn=nd.label(dark)
        for i in range(1,hn+1):
            m=hl==i
            if m.sum()>=holes: bgm|=m
    fg=~bgm
    fl,fn=nd.label(fg,structure=np.ones((3,3)))
    if fn:
        sz=nd.sum(fg,fl,range(1,fn+1)); keep=np.isin(fl,[i+1 for i,s in enumerate(sz) if s>=min_area])
    else: keep=fg
    alpha=keep.astype(float)
    edge=keep&nd.binary_dilation(~keep)&(d<tol*2.5)
    alpha[edge]=np.clip((d[edge]-tol*0.5)/(tol*2),0.25,1)
    o=Image.fromarray(np.dstack([c,alpha*255]).astype(np.uint8),'RGBA')
    bb=o.getbbox(); return o.crop(bb) if bb else o
def fit(img,size,pad=0.04,upscale=True):
    w,h=img.size; s=(size*(1-2*pad))/max(w,h)
    if not upscale: s=min(s,1.0)
    r=img.resize((max(1,round(w*s)),max(1,round(h*s))),Image.LANCZOS) if abs(s-1)>1e-3 else img
    o=Image.new('RGBA',(size,size)); o.alpha_composite(r,((size-r.size[0])//2,(size-r.size[1])//2)); return o
UI="coin gem key gear gift scroll ad bag chest shop helmet torii swords star skull sword drop fog heart shield lock armor ring talisman chest_gold bolt close check stone music sound hourglass".split()
COLS=[90,272,455,630,800,975,1180]
ROWS=[(38,124),(158,242),(272,353),(382,466),(492,566),(595,665)]
def ui_boxes():
    b={}
    for i,n in enumerate(UI):
        c,r=i%6,i//6; b[n]=(COLS[c],ROWS[r][0],COLS[c+1],ROWS[r][1])
    return b
EQ=[["eq_iron_katana","eq_grave_cleaver","eq_oathbreaker_blade","eq_crimson_reaper"],
["eq_tattered_haori","eq_penitent_shroud","eq_crypt_plate","eq_sovereign_mail"],
["eq_bone_signet","eq_iron_band","eq_blood_loop","eq_eclipse_band"],
["eq_ember_charm","eq_ashen_rosary","eq_void_bell","eq_warden_seal"]]
EQ_COLS=[440,610,800,1000,1210]; EQ_ROWS=[(722,783),(822,890),(924,978),(1009,1054)]
def eq_boxes():
    return {n:(EQ_COLS[c],EQ_ROWS[r][0],EQ_COLS[c+1],EQ_ROWS[r][1]) for r,row in enumerate(EQ) for c,n in enumerate(row)}
MISC={"ember":(60,760,180,893),"ember_idle":(240,752,375,893),"pause":(108,1145,172,1212),"dot":(288,1160,338,1205),
"chev_l":(420,1150,475,1212),"chev_r":(490,1150,540,1212),"app":(905,1132,1010,1216)}

def fit_px(img,size,pad=0.04):
    """Scale pixel art to fill the cell: integer nearest upscale first, then a smooth downscale (keeps blocks crisp)."""
    w,h=img.size; target=size*(1-2*pad); k=max(1,int(np.ceil(target/max(w,h))))
    big=img.resize((w*k,h*k),Image.NEAREST)
    s=target/max(big.size)
    r=big.resize((max(1,round(big.size[0]*s)),max(1,round(big.size[1]*s))),Image.LANCZOS)
    o=Image.new('RGBA',(size,size)); o.alpha_composite(r,((size-r.size[0])//2,(size-r.size[1])//2)); return o
