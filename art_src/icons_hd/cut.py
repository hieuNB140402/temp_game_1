import sys, json, numpy as np
from PIL import Image
from collections import deque
import os
HERE=os.path.dirname(os.path.abspath(__file__))
SRC=os.path.join(HERE,'icon_sheet.png')
im=Image.open(SRC).convert('RGBA'); A=np.asarray(im).astype(int)

def label(mask):
    h,w=mask.shape; lab=np.zeros((h,w),int); n=0; sizes=[]
    for y in range(h):
        for x in range(w):
            if mask[y,x] and not lab[y,x]:
                n+=1; q=deque([(y,x)]); lab[y,x]=n; c=0; t=False
                while q:
                    cy,cx=q.popleft(); c+=1
                    if cy in(0,h-1) or cx in(0,w-1): t=True
                    for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
                        ny,nx=cy+dy,cx+dx
                        if 0<=ny<h and 0<=nx<w and mask[ny,nx] and not lab[ny,nx]:
                            lab[ny,nx]=n; q.append((ny,nx))
                sizes.append((c,t))
    return lab,sizes

def cut(box, tol=34, keep_min=60, drop_touch=0.15, holes=0):
    x0,y0,x1,y1=box
    c=A[y0:y1,x0:x1,:3]; h,w,_=c.shape
    ring=np.concatenate([c[3:8,8:-8].reshape(-1,3),c[-8:-3,8:-8].reshape(-1,3),c[8:-8,3:8].reshape(-1,3),c[8:-8,-8:-3].reshape(-1,3)])
    bg=np.median(ring,0)
    d=np.sqrt(((c-bg)**2).sum(2))
    near=d<tol
    # flood from border through near-bg pixels
    bgm=np.zeros((h,w),bool); q=deque()
    for y in range(h):
        for x in (0,w-1):
            if near[y,x] and not bgm[y,x]: bgm[y,x]=True; q.append((y,x))
    for x in range(w):
        for y in (0,h-1):
            if near[y,x] and not bgm[y,x]: bgm[y,x]=True; q.append((y,x))
    while q:
        cy,cx=q.popleft()
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=cy+dy,cx+dx
            if 0<=ny<h and 0<=nx<w and near[ny,nx] and not bgm[ny,nx]:
                bgm[ny,nx]=True; q.append((ny,nx))
    if holes:
        hl,hs=label(near&~bgm)
        for i,(sz,t) in enumerate(hs,1):
            if sz>=holes: bgm|=hl==i
    fg=~bgm
    lab,sizes=label(fg)
    keep=np.zeros_like(fg)
    big=max(s for s,_ in sizes) if sizes else 0
    for i,(s,t) in enumerate(sizes,1):
        if s>=keep_min and not (t and s<big*drop_touch):
            keep|=lab==i
    alpha=np.where(keep,255,0).astype(np.uint8)
    # soften: pixels close to bg at the edge get partial alpha
    nb=np.zeros_like(bgm); nb[1:]|=bgm[:-1]; nb[:-1]|=bgm[1:]; nb[:,1:]|=bgm[:,:-1]; nb[:,:-1]|=bgm[:,1:]
    edge=keep&nb&(d<tol*1.8)
    alpha[edge]=np.clip((d[edge]-tol*0.6)/(tol*1.2)*255,60,255).astype(np.uint8)
    out=np.dstack([c.astype(np.uint8),alpha])
    o=Image.fromarray(out,'RGBA')
    bb=o.getbbox(); return o.crop(bb) if bb else o, bg

def fit(img,size,pad=0.04):
    w,h=img.size; s=(size*(1-2*pad))/max(w,h)
    r=img.resize((max(1,round(w*s)),max(1,round(h*s))),Image.LANCZOS)
    o=Image.new('RGBA',(size,size)); o.alpha_composite(r,((size-r.size[0])//2,(size-r.size[1])//2)); return o
