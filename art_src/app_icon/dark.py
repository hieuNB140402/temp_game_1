"""Light on darkness: everything is a float picture to which light is added. Coordinates are points of the finished picture; it is drawn Q times as large."""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from solid import V,ell,box,ball,horn,smin,rot,march,light as lights
from px import rgb,font
import os
Q=int(os.environ.get("DARK_Q","2"))
c3=lambda h:np.array(rgb(h),np.float32)/255.
class Pic:
    def __init__(s,w,h,base='030306'): s.w,s.h,s.ox=w,h,0; y,x=np.mgrid[0:h*Q,0:w*Q].astype(np.float32); s.X,s.Y=(x+.5)/Q,(y+.5)/Q; s.a=np.zeros((h*Q,w*Q,3),np.float32)+c3(base)
    def add(s,m,col,k=1.): s.a+=(m*k)[...,None]*c3(col)
    def cover(s,m,col,k=1.): m=np.clip(m*k,0,1)[...,None]; s.a=s.a*(1-m)+c3(col)*m
    def poly(s,*ps,soft=0):
        im=Image.new('L',(s.w*Q*2,s.h*Q*2)); d=ImageDraw.Draw(im)
        for p in ps: d.polygon([((a+s.ox)*Q*2,b*Q*2) for a,b in p],fill=255)
        m=np.array(im.resize((s.w*Q,s.h*Q),Image.BOX),np.float32)/255; return nd.gaussian_filter(m,soft*Q) if soft else m
    def glow(s,m,cols,sig=(3,10,34),k=(.9,.7,.6)):
        for q,c,g in zip(sig,cols,k):
            f=max(1,int(q*Q//6)); t=nd.gaussian_filter(m[::f,::f],q*Q/f); t=np.array(Image.fromarray(t).resize((m.shape[1],m.shape[0]),Image.BICUBIC)); s.add(t/max(t.max(),1e-6),c,g)
    def out(s,seed=1,grain=.012):
        a=1-np.exp(-np.maximum(s.a,0)*1.55); a=a/(1-np.exp(-1.55)); im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((s.w,s.h),Image.LANCZOS); g=np.random.default_rng(seed).normal(0,grain*255,(s.h,s.w,1)); return Image.fromarray(np.clip(np.array(im).astype(np.float32)+g,0,255).astype(np.uint8))
def fbm(X,Y,seed,s=60.,o=5):
    g=np.random.default_rng(seed); r=np.zeros_like(X); t=0
    for i in range(o): n=g.random((96,96)).astype(np.float32); r+=nd.map_coordinates(n,[(Y/s*2**i)%96,(X/s*2**i)%96],order=1,mode='grid-wrap')*.5**i; t+=.5**i
    return r/t
def ring(p,cx,cy,r,bright=-.8,warm='ff9a4a',cold='8f86ff',w=1.4,rays=1.,seed=3,k=1.,spread=1.):
    """the rim of a sun gone dark: a thread of light, strongest at one place"""
    dx,dy=p.X-cx,p.Y-cy; D=np.hypot(dx,dy); A=np.arctan2(dy,dx); q=np.abs((A-bright+np.pi)%(2*np.pi)-np.pi); s=.16+.84*np.exp(-(q/1.15)**2); g=np.random.default_rng(seed); n=g.random(256); t=(A/(2*np.pi)*256)%256; i=np.floor(t).astype(int)%256; f=t%1; f=f*f*(3-2*f); N=n[i]*(1-f)+n[(i+1)%256]*f; n2=g.random(40); t=(A/(2*np.pi)*40)%40; i=np.floor(t).astype(int)%40; f=t%1; f=f*f*(3-2*f); N=N*.35+(n2[i]*(1-f)+n2[(i+1)%40]*f)*.65
    out=D>=r; mix=np.clip(.5+dx/r*.5,0,1)[...,None]; col=c3(warm)*(1-mix)+c3(cold)*mix; e=(D-r)/r
    s_=s*np.exp(-np.maximum(e,0)*(26-14*N)/spread)*(.4+N*.9*rays)*out*.75+s*np.exp(-np.maximum(e,0)*5/spread)*.16*out
    p.a+=(s_*k)[...,None]*col; line=np.exp(-((D-r)/w)**2)*s; p.add(line,'fff4e6',1.5*k); p.cover((D<r-w).astype(np.float32),'020204'); bx,by=cx+np.cos(bright)*r,cy+np.sin(bright)*r; return bx,by
def flare(p,x,y,size,col='fff2e0',tint='ff9a4a',k=1.):
    dx,dy=np.abs(p.X-x),np.abs(p.Y-y); d=np.hypot(dx,dy); p.add(np.exp(-(d/(size*.06))**2),col,2*k); p.add(1/(1+(d/(size*.07))**2),tint,.9*k); p.add(np.exp(-dx/(size*.42))*np.exp(-(dy/(size*.012))**2),col,.9*k); p.add(np.exp(-dy/(size*.3))*np.exp(-(dx/(size*.012))**2),col,.7*k)
def solid(p,f,cx,cy,size,warm='ff9a4a',cold='8f86ff',wl=(-.93,.3,-.05),cl=(.95,.25,-.05),k=1.,spec=34,n=None):
    n=n or int(size*Q); hit,no,q,ao=march(f,n,1.,steps=130); w,c=lights(no,ao,wl,cl,spec=spec); lay=np.zeros((n,n,4),np.float32); lay[...,:3]=((w**1.15)[...,None]*c3(warm)*1.5+(c**1.15)[...,None]*c3(cold)*1.5+(np.maximum(w,c)**5)[...,None]*1.6)*k; lay[...,3]=nd.gaussian_filter(hit.astype(np.float32),.7)
    x,y=int((cx-size/2)*Q),int((cy-size/2)*Q); H,W=p.a.shape[:2]; x0,y0,x1,y1=max(x,0),max(y,0),min(x+n,W),min(y+n,H); L=lay[y0-y:y1-y,x0-x:x1-x]; m=L[...,3:]; p.a[y0:y1,x0:x1]=p.a[y0:y1,x0:x1]*(1-m)+L[...,:3]*m; return hit,q
def sword_poly(cx,tip,base,w,guard=None,grip=None,up=1):
    """the outline of a sword; tip, base: y; the grip runs on past the base"""
    s=1 if base>tip else -1; g=guard or w*3.4; h=grip or abs(base-tip)*.3; t=w*2.6
    return [[(cx,tip),(cx+w*.72,tip+s*t),(cx+w,base),(cx-w,base),(cx-w*.72,tip+s*t)],[(cx-g,base-s*w*.5),(cx-g*.9,base+s*w*.9),(cx,base+s*w*1.3),(cx+g*.9,base+s*w*.9),(cx+g,base-s*w*.5),(cx,base-s*w*.1)],[(cx-w*.34,base),(cx+w*.34,base),(cx+w*.34,base+s*h),(cx-w*.34,base+s*h)],[(cx+np.cos(a)*w*.72,base+s*h+np.sin(a)*w*.72) for a in np.linspace(0,6.283,28)]]
