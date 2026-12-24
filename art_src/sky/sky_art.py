"""Draws the skies of chapters 4 and 5: usage <venv python> -I sky_art.py <project>
moon_<0..3>.png (wane, wane, dark, bright), sun.png, black flame sheet, 4 status icons, two graded backgrounds."""
import sys, os, json
import numpy as np
from PIL import Image
P=sys.argv[1]; D=P+'/assets/sprites/vfx/sky'; os.makedirs(D,exist_ok=True)
rng=np.random.default_rng(7)
def hexc(h,a=255): return np.array([int(h[i:i+2],16) for i in (0,2,4)]+[a],np.uint8)
N=72; yy,xx=np.mgrid[0:N,0:N]; cx=cy=(N-1)/2; R=22
r=np.hypot(xx-cx,yy-cy)
def noise(n,s,seed):
    g=np.random.default_rng(seed).random((n//s+3,n//s+3)); 
    y,x=np.mgrid[0:n,0:n]/s; i=y.astype(int); j=x.astype(int); fy=y-i; fx=x-j
    fy=fy*fy*(3-2*fy); fx=fx*fx*(3-2*fx)
    return (g[i,j]*(1-fy)+g[i+1,j]*fy)*(1-fx)+(g[i,j+1]*(1-fy)+g[i+1,j+1]*fy)*fx
tex=noise(N,9,3)*.6+noise(N,4,4)*.4
crat=[(-8,-6,5),(6,3,6),(-3,10,4),(10,-9,3),(-13,4,3),(2,-14,3)]
def moon(shade_off, tones, rim, halo, broken=False):
    im=np.zeros((N,N,4),np.uint8)
    ang=np.arctan2(yy-cy,xx-cx)
    wob=1+0.05*np.sin(ang*7+1)+0.04*np.sin(ang*13)
    for k,(rad,c,a) in enumerate(halo):
        m=(r<rad*wob); im[m]=hexc(c,a)
    disc=r<=R+.3
    v=tex.copy()
    for (dx,dy,cr) in crat:
        q=np.hypot(xx-cx-dx,yy-cy-dy); v[q<cr]-=.28; v[(q>=cr)&(q<cr+1.3)&(xx+yy<cx+cy+dx+dy)]+=.22
    v-= (r/R)**3*.18
    idx=np.clip(((v+.12)*len(tones)).astype(int),0,len(tones)-1)
    for i,c in enumerate(tones): im[disc&(idx==i)]=hexc(c)
    if shade_off is not None:
        sh=disc&(np.hypot(xx-cx-shade_off[0],yy-cy-shade_off[1])<shade_off[2])
        im[sh]=hexc('120d1f'); im[sh&(tex>.62)]=hexc('1a1430')
    edge=disc&(r>R-1.0)
    if rim: im[edge&~(im[...,0]<40)]=hexc(rim)
    return im
T=['8f86a8','b3abc4','d6cfde','efeaf0']
ms=[moon((15,-3,20),T,'f6f2f4',[(27,'4a3f74',70)]),
    moon((7,-2,21.5),T,'f6f2f4',[(25.5,'3b3160',60)])]
dk=np.zeros((N,N,4),np.uint8); a=np.arctan2(yy-cy,xx-cx)
fl=R+2.5+2.2*np.sin(a*5+.6)+1.8*np.sin(a*11+2)+1.2*np.sin(a*17)
dk[r<fl+5]=hexc('2a1038',120); dk[r<fl]=hexc('5c1f5e',220); dk[r<R+1.4]=hexc('c2478f'); dk[(r<R+1.4)&(xx+yy<cx+cy-14)]=hexc('f2c9e2'); dk[r<=R]=hexc('07050c'); dk[(r<=R)&(tex>.66)]=hexc('110b1b')
ms.append(dk)
ms.append(moon(None,['b8b0cc','d9d3e4','f2eef5','ffffff'],'ffffff',[(35,'5a4c92',55),(30,'8d7fd0',90),(26,'cfc6f4',150)]))
for i,m in enumerate(ms): Image.fromarray(m).save(D+'/moon_%d.png'%i,optimize=True)
# the black sun: a disc with a mane of fire
M=96; y2,x2=np.mgrid[0:M,0:M]; c=(M-1)/2; r2=np.hypot(x2-c,y2-c); a2=np.arctan2(y2-c,x2-c); n2=noise(M,6,9)
F=8; W=M*F; sheet=np.zeros((M,W,4),np.uint8)
for f in range(F):
    ph=f/F*2*np.pi
    L=26+ (3.0*np.sin(a2*6+ph)+2.6*np.sin(a2*10-ph+1)+2.2*np.sin(a2*17+2*ph)+1.5*np.sin(a2*29-ph))*.9
    s=np.zeros((M,M,4),np.uint8)
    s[r2<L+8]=hexc('3a0a10',110); s[r2<L+3.5]=hexc('7d1712',235); s[r2<L]=hexc('d2401a'); s[r2<np.minimum(L-1.6,26.5)]=hexc('ffb455'); s[r2<24.8]=hexc('fff0cf'); s[r2<23.6]=hexc('050305'); s[(r2<23)&(n2>.66)]=hexc('140708')
    sheet[:,f*M:(f+1)*M]=s
Image.fromarray(sheet).save(D+'/sun.png',optimize=True)
# black flame: 30 x 36, 8 frames of rolling fire: a black heart, a thin deep red edge, a few embers
w,h,F=26,32,8; fs=np.zeros((h,w*F,4),np.uint8); y,x=np.mgrid[0:h,0:w]
def pnoise(sx,sy,seed,py=32):   # periodic down the page, so the roll loops
    g=np.random.default_rng(seed).random((py//sy,w//sx+3)); g=np.vstack([g,g,g,g])
    def at(yo):
        a=((y+yo)%py)/sy; b=x/sx; i=a.astype(int); j=b.astype(int); fy=a-i; fx=b-j; fy=fy*fy*(3-2*fy); fx=fx*fx*(3-2*fx)
        return (g[i,j]*(1-fy)+g[i+1,j]*fy)*(1-fx)+(g[i,j+1]*(1-fy)+g[i+1,j+1]*fy)*fx
    return at
n1,n2b=pnoise(6,8,21),pnoise(3,4,22)
from scipy.ndimage import binary_erosion,label
for f in range(F):
    t=(h-1-y)/(h-1); u=(x-(w-1)/2)/((w-1)/2)
    nz=n1(f*4)*.65+n2b(f*8)*.35
    sway=.22*t*np.sin(t*5-f/F*2*np.pi)
    body=1.25-1.05*t-((np.abs(u-sway))**2.0)*(1.0+1.9*t)+(nz-.5)*(.55+1.55*t)
    body[-3:]-=np.abs(u[-3:])*.5
    on=body>.36; lab,n=label(on)
    if n>1:
        big=1+np.argmax([ (lab==k+1).sum() for k in range(n)]); spark=on&(lab!=big); on=lab==big
    else: spark=np.zeros_like(on)
    inn=binary_erosion(on,border_value=1); inn2=binary_erosion(inn,border_value=1)
    s=np.zeros((h,w,4),np.uint8); s[on]=hexc('d8402a'); s[on&(t>.5)&~inn]=hexc('ff8a45'); s[inn]=hexc('7a1322'); s[inn2]=hexc('0a0509'); s[spark]=hexc('c9402a')
    fs[:,f*w:(f+1)*w]=s
Image.fromarray(fs).save(D+'/black_flame.png',optimize=True)
# status icons 64
U=P+'/assets/sprites/ui/status/'
def icon(im,name,k=1):
    a=Image.fromarray(im); b=a.getbbox(); a=a.crop(b); s=max(a.size)
    if s<=32: a=a.resize((a.width*2,a.height*2),0); 
    elif s>62: a=a.resize((round(a.width*62/s),round(a.height*62/s)),0)
    o=Image.new('RGBA',(64,64)); o.paste(a,((64-a.width)//2,(64-a.height)//2)); o.save(U+name+'.png',optimize=True)
q=int(cx-R-5); z=slice(q,N-q)
icon(ms[1][z,z],'moon_wane'); icon(ms[2][z,z],'moon_dark'); icon(ms[3][z,z],'moon_bright'); ic=fs[:,w*2:w*3].copy(); ic[(ic[...,3]>0)&(ic[...,0]<20)]=hexc('2b0a18'); icon(ic,'black_fire')
# graded backgrounds
bg=Image.open(P+'/assets/sprites/backgrounds/bg_battle.png').convert('RGB'); A=np.asarray(bg).astype(float)
L=(A@[.3,.59,.11])/255
def grade(L,stops):
    ks=[s[0] for s in stops]; cs=np.array([[int(s[1][i:i+2],16) for i in (0,2,4)] for s in stops],float)
    return np.stack([np.interp(L,ks,cs[:,i]) for i in range(3)],-1)
H=L.shape[0]; yv=np.linspace(0,1,H)[:,None]
def q8(a,n=40): return np.round(a/255*n)/n*255
g4=grade(L,[(0,'05040a'),(.15,'110e20'),(.32,'2a2447'),(.5,'4b4172'),(.7,'7467a0'),(1,'a99fcb')])
L5=L[:,::-1]; g5=grade(L5,[(0,'040203'),(.15,'13080b'),(.32,'2e0f13'),(.5,'5a1a17'),(.68,'95351d'),(1,'d98445')])
for g,n in ((g4,'bg_ch4'),(g5,'bg_ch5')):
    Image.fromarray(q8(g).clip(0,255).astype(np.uint8)).save(P+'/assets/sprites/backgrounds/%s.png'%n,optimize=True)
# contact sheet
if len(sys.argv)>2:
    o=Image.new('RGB',(1500,900),(20,18,28)); X=0
    for i,m in enumerate(ms): im=Image.fromarray(m).resize((N*3,N*3),0); o.paste(im,(X,0),im); X+=N*3+4
    im=Image.fromarray(sheet[:,:M*2]).resize((M*6,M*3),0); o.paste(im,(0,230),im)
    im=Image.fromarray(fs).resize((w*F*5,h*5),0); o.paste(im,(600,250),im)
    for i,n in enumerate(['moon_wane','moon_dark','moon_bright','black_fire']): im=Image.open(U+n+'.png').resize((128,128),0); o.paste(im,(i*140,560),im)
    for i,n in enumerate(['bg_ch4','bg_ch5']): im=Image.open(P+'/assets/sprites/backgrounds/%s.png'%n).resize((250,444)); o.paste(im,(960+i*260,450))
    o.save(sys.argv[2])
