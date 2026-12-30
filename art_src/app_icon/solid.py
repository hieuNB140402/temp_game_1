"""Solid shapes lit by a warm light from the left and a cold one from the right, drawn as pixels of a few tones."""
import numpy as np
from px import *
from scipy import ndimage as nd
V=lambda *a:np.array(a,np.float32)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ell(p,c,r): q=(p-V(*c))/V(*r); l=np.linalg.norm(q,axis=-1); return (l-1)*min(r)
def box(p,c,b,r=.02): q=np.abs(p-V(*c))-V(*b)+r; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def ball(p,c,r): return np.linalg.norm(p-V(*c),axis=-1)-r
def horn(p,pts,r0,r1,n=15,k=.03):
    a,b,c,d=[V(*q) for q in pts]; o=None
    for i in range(n):
        t=i/(n-1); q=a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3; e=ball(p,q,r0*(1-t)**.8+r1); o=e if o is None else smin(o,e,k)
    return o
def rot(p,ax,a): c,s=np.cos(a),np.sin(a); x,y,z=p[...,0],p[...,1],p[...,2]; return np.stack({'x':(x,c*y-s*z,s*y+c*z),'y':(c*x+s*z,y,-s*x+c*z),'z':(c*x-s*y,s*x+c*y,z)}[ax],-1)
def march(f,n=256,scale=1.,steps=70):
    """f(p) -> distance; an orthographic look along -z. Returns hit, normal, point, how open the place is"""
    y,x=np.mgrid[0:n,0:n]; x=(x+.5-n/2)/(n/2)*scale; y=-(y+.5-n/2)/(n/2)*scale
    p=np.stack([x,y,np.full_like(x,1.6)],-1).astype(np.float32); live=np.ones((n,n),bool); hit=np.zeros((n,n),bool)
    for _ in range(steps):
        i=np.where(live); d=f(p[i]); p[i[0],i[1],2]-=d*.72; h=d<.004; hit[i[0][h],i[1][h]]=True; g=h|(p[i][:,2]<-1.6); live[i[0][g],i[1][g]]=False
        if not live.any(): break
    i=np.where(hit); q=p[i]; e=.006; N=np.stack([f(q+V(*(np.eye(3)[k]*e)))-f(q-V(*(np.eye(3)[k]*e))) for k in range(3)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9
    ao=np.clip(f(q+N*.09)/.09,0,1)*.6+np.clip(f(q+N*.25)/.25,0,1)*.4; no=np.zeros((n,n,3)); no[i]=N; A=np.zeros((n,n)); A[i]=ao; return hit,no,p,A
def light(no,ao,w=(-.72,.5,.42),c=(.8,.28,.32),top=.0,spec=22):
    """how strong the warm and the cold light are at each pixel"""
    o=[]
    for l in(w,c):
        l=V(*l)/np.linalg.norm(l); d=np.clip(no@l,0,1); h=l+V(0,0,1); h=h/np.linalg.norm(h); s=np.clip(no@h,0,1)**spec; o.append((d**1.25*.8+.03)*(.25+.75*ao)+s*.5*ao)
    return o
def shade(img,hit,w,c,warm,cold,dith=.55,bias=0.): m=hit&(w+bias>=c); put(img,m,ramp(w,warm,dith)); put(img,hit&~m,ramp(c,cold,dith))
def ink(img,hit,p,col='07050a',step=.09,n=2):
    z=np.where(hit,p[...,2],-9); e=np.zeros_like(hit)
    for a in(0,1):
        for s in(1,-1): e|=hit&((np.roll(z,s,a)-z)>step)
    put(img,e,col); put(img,grow(hit,n)&~hit,col)
STEEL_W=['1a0c10','3e1a18','75331f','b5602c','e79a48','ffd58a','fff6dc']; STEEL_C=['0c0c1a','1e2140','3b4274','636fae','97a4d8','ccd6f6','ffffff']
BONE_W=['1c0e0e','4a2418','8a4a28','c78a4e','ecc286','fbe8c0','fffaf0']; BONE_C=['12101e','2a2848','4c4c7c','7c80ae','b0b6d6','dde2f2','ffffff']
GOLD=['1e0a0a','4c1c10','8c3f16','cc7a22','f2b340','ffe08a','fffbe0']; RED=['14060a','3a0c14','6a1420','a02030','d8484a','ff9a80','ffe8d8']
def bevel(m,wid=6.):
    """a flat mask -> normals of a chiselled plate"""
    d=np.minimum(nd.distance_transform_edt(m),wid); d=nd.gaussian_filter(d,.8); gy,gx=np.gradient(d); n=np.stack([-gx,gy,np.full(m.shape,.62)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
BLADE_W=['1c1216','46323a','806a6c','b8a498','e6d6bc','fff4de','ffffff']
def grit(no,amt,seed=1,s=1.2):
    g=np.random.default_rng(seed); q=no+(nd.gaussian_filter(g.normal(0,1,no.shape[:2]),s)*amt)[...,None]*V(1,.7,0); return q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1e-6)
