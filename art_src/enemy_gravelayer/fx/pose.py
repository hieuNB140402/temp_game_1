"""python -I pose.py <folder of the rig> <out.png> <columns> clip:t,t,... : the rig drawn as the game shows it (one cell of the grid sampled once)"""
import json,math,sys
import numpy as np
from PIL import Image,ImageDraw
R=r=P=None; T={}
def use(folder):
    global R,r,P
    R=str(folder).rstrip('/')+'/'; r=json.load(open(R+'rig.json')); P={p['name']:p for p in r['parts']}; T.clear()
def val(keys,t):
    a=b=keys[0]
    for k in keys:
        if k[0]<=t+1e-6:a=b=k
        else:b=k;break
    u=0 if b[0]<=a[0] else (t-a[0])/(b[0]-a[0]); return [x+(y-x)*u for x,y in zip(a[1:6],b[1:6])]
def tex(n):
    if n not in T:T[n]=np.asarray(Image.open(R+P[n]['texture']).convert('RGBA'))
    return T[n]
def draw(clip,t):
    A=r['anims'][clip]; tr={x['part']:x['keys'] for x in A['tracks']}; sw=A.get('swap',{}); W={}; S=r['size']; G=r['grid']; n=S//G; o=np.zeros((n,n,4),np.uint8)
    yy,xx=np.mgrid[0:n,0:n]; X=(xx+.5)*G; Y=(yy+.5)*G
    for p in r['parts']:
        d=val(tr[p['name']],t) if p['name'] in tr else [0,0,0,1,1]; par=P.get(p['parent']); px,py=p['pivot']; m0=W[p['parent']] if par else (0,0,0,1)
        q=par['pivot'] if par else (0,0); lx,ly=px-q[0]+d[0],py-q[1]+d[1]; c,s=math.cos(math.radians(m0[2])),math.sin(math.radians(m0[2])); W[p['name']]=(m0[0]+(lx*c-ly*s)*m0[3],m0[1]+(lx*s+ly*c)*m0[3],m0[2]+d[2],m0[3]*d[3])
    show={}
    for base,L in r['swaps'].items():
        now=base
        for k,v in sw.get(base,[]):
            if k<=t+1e-6: now=v
        for v in L: show[v]=(v==now)
    for p in sorted(r['parts'],key=lambda p:p['z']):
        if p['texture']=='_empty.png' or not show.get(p['name'],True): continue
        x,y,a,k=W[p['name']]
        if k<.05: continue
        im=tex(p['name']); c,s=math.cos(math.radians(-a)),math.sin(math.radians(-a)); u=((X-x)*c-(Y-y)*s)/k+p['pivot'][0]-p['origin'][0]; v=((X-x)*s+(Y-y)*c)/k+p['pivot'][1]-p['origin'][1]
        i,j=np.floor(u).astype(int),np.floor(v).astype(int); ok=(i>=0)&(j>=0)&(i<im.shape[1])&(j<im.shape[0]); px=np.zeros_like(o); px[ok]=im[j[ok],i[ok]]; m=px[...,3]>127; o[m]=px[m]
    return o
if __name__=='__main__':
    use(sys.argv.pop(1)); L=[(c.split(':')[0],float(t)) for c in sys.argv[3:] for t in c.split(':')[1].split(',')]; C=int(sys.argv[2]); s=3; b=(22,20,150,146); w,h=(b[2]-b[0])*s,(b[3]-b[1])*s
    S=Image.new('RGBA',(C*w,-(-len(L)//C)*h),(86,96,104,255)); d=ImageDraw.Draw(S)
    for i,(c,t) in enumerate(L):
        S.alpha_composite(Image.fromarray(draw(c,t)).crop(b).resize((w,h),0),(i%C*w,i//C*h)); d.line([(i%C*w,i//C*h+(137-b[1])*s),(i%C*w+w,i//C*h+(137-b[1])*s)],fill=(200,120,60)); d.text((i%C*w+4,i//C*h+4),f'{c} {t}',fill=(255,255,0))
    S.convert('RGB').save(sys.argv[1])
