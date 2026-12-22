"""python -I pixelize.py <png> <period> <out png> : finds the grid phase, takes the median colour of each block's centre, alpha by majority."""
import sys,numpy as np
from PIL import Image
f,p,o=sys.argv[1],float(sys.argv[2]),sys.argv[3]
a=np.asarray(Image.open(f).convert('RGBA')).astype(float)
al=a[...,3]>128
g=np.where(al,a[...,:3].sum(2),900)
def phase(ax):
    d=np.minimum(np.abs(np.diff(g,axis=ax)),200).sum(1-ax)
    best=max(((sum(d[int(round(o0+k*p))-1] for k in range(1,int((len(d)-o0)/p))) ,o0,) for o0 in np.arange(0,p,0.25)))
    return best[1]
# refine the period too
best=None
for q in np.arange(p-0.12,p+0.12,0.01):
    p0=p; p=q
    px,py=phase(1),phase(0)
    s=0
    for ax,o0 in((1,px),(0,py)):
        d=np.minimum(np.abs(np.diff(g,axis=ax)),200).sum(1-ax); s+=sum(d[int(round(o0+k*p))-1] for k in range(1,int((len(d)-o0)/p)))
    if best is None or s>best[0]: best=(s,q,px,py)
    p=p0
s,p,px,py=best; print('period',p,'phase',px,py)
nx,ny=int((a.shape[1]-px)/p),int((a.shape[0]-py)/p)
out=np.zeros((ny,nx,4),np.uint8)
for j in range(ny):
    for i in range(nx):
        x0,y0=px+i*p,py+j*p; m=p*0.28
        b=a[int(y0+m):int(y0+p-m)+1,int(x0+m):int(x0+p-m)+1].reshape(-1,4)
        if (b[:,3]>128).mean()>0.5: out[j,i,:3]=np.median(b[b[:,3]>128][:,:3],0); out[j,i,3]=255
ys,xs=np.nonzero(out[...,3]); print('bbox',xs.min(),xs.max(),ys.min(),ys.max(),'size',xs.max()-xs.min()+1,ys.max()-ys.min()+1)
out=out[ys.min():ys.max()+1,xs.min():xs.max()+1]
Image.fromarray(out).save(o); Image.fromarray(out).resize((out.shape[1]*12,out.shape[0]*12),0).save(o.replace('.png','_x12.png'))
bg=Image.new('RGBA',(out.shape[1]*12,out.shape[0]*12),(120,150,120,255)); bg.alpha_composite(Image.fromarray(out).resize(bg.size,0)); bg.save(o.replace('.png','_view.png'))
