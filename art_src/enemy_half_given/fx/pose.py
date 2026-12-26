"""pose.py <rig dir> <out png> <scale> <clip:t,t,..> ... : poses drawn off the rig on its own grid, without Godot."""
import json,sys,math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
D=Path(sys.argv[1]); R=json.load(open(D/'rig.json')); P={p['name']:p for p in R['parts']}; G=R['grid']; IM={}
def pic(n):
    if n not in IM: i=Image.open(D/P[n]['texture']).convert('RGBA'); IM[n]=np.asarray(i)[::G,::G] if i.width>4 else None
    return IM[n]
def val(ks,t):
    a=ks[0]
    if t<=a[0]: return a[1:-1]
    for b in ks[1:]:
        if t<=b[0]: u=(t-a[0])/max(1e-6,b[0]-a[0]); u=u if b[-1]=='l' else u*u*(3-2*u); return [p+(q-p)*u for p,q in zip(a[1:-1],b[1:-1])]
        a=b
    return a[1:-1]
def draw(clip,t,W=250,H=250):
    A=R['anims'][clip]; tr={k['part']:val(k['keys'],t) for k in A['tracks']}; sw={}
    for n,ks in A.get('swap',{}).items():
        for q in ks:
            if q[0]<=t+1e-6: sw[n]=q[1]
    M={}
    def world(n):
        if n in M: return M[n]
        p=P[n]; v=tr.get(n,[0,0,0,1,1]); L=np.eye(3)
        if p['parent']: par=world(p['parent']); o=P[p['parent']]['pivot']
        else: par=np.eye(3); o=(0,0)
        c,s=math.cos(math.radians(v[2])),math.sin(math.radians(v[2])); L=np.array([[c*v[3],-s*v[4],p['pivot'][0]-o[0]+v[0]],[s*v[3],c*v[4],p['pivot'][1]-o[1]+v[1]],[0,0,1]]); M[n]=par@L; return M[n]
    out=np.zeros((H,W,4),np.uint8); yy,xx=np.mgrid[0:H,0:W]; X=(xx+.5)*G; Y=(yy+.5)*G
    hidden={m for v in R.get('swaps',{}).values() for m in v[1:]}
    for p in sorted(R['parts'],key=lambda q:P[sw.get(q['name'],q['name'])]['z']):
        n=p['name']
        if n in hidden: continue
        s=sw.get(n,n)
        a=pic(sw.get(n,n)); 
        if a is None: continue
        try: I=np.linalg.inv(world(n))
        except Exception: continue
        lx=I[0,0]*X+I[0,1]*Y+I[0,2]+p['pivot'][0]-p['origin'][0]; ly=I[1,0]*X+I[1,1]*Y+I[1,2]+p['pivot'][1]-p['origin'][1]
        u=np.floor(lx/G).astype(int); v=np.floor(ly/G).astype(int); ok=(u>=0)&(v>=0)&(u<a.shape[1])&(v<a.shape[0]); c=np.zeros_like(out); c[ok]=a[v[ok],u[ok]]; m=c[...,3]>0; out[m]=c[m]
    return out
if __name__=='__main__':
    f=float(sys.argv[3]); T=[]
    for a in sys.argv[4:]:
        c,ts=a.split(':'); T+=[(c,float(t)) for t in ts.split(',')]
    x0,y0,x1,y1=map(int,__import__("os").environ.get("BOX","50,88,172,222").split(",")); n=len(T); cols=min(n,max(1,int(1800//((x1-x0)*f)))); w,h=int((x1-x0)*f),int((y1-y0)*f); S=Image.new('RGB',(cols*w,((n-1)//cols+1)*h),(98,126,118)); d=ImageDraw.Draw(S)
    for i,(c,t) in enumerate(T):
        m=Image.fromarray(draw(c,t)[y0:y1,x0:x1]).resize((w,h),0); o=(i%cols*w,i//cols*h); S.paste(m,o,m); d.text((o[0]+4,o[1]+2),f'{c} {t}',fill='white'); d.line([(o[0],o[1]+int((215-y0)*f)),(o[0]+w,o[1]+int((215-y0)*f))],fill=(60,80,74))
    S.save(sys.argv[2])
