import sys
from solid import *
import solid,px
_ho=solid.horn
def horn(p,pts,r0,r1,n=15,k=.03): return _ho(p,pts,r0,r1*1.9,n+11,k)
# drawn at K times the 256 grid and brought down to 512: smooth edges and tones, no visible cells
K=3
def grow(m,n=1,diag=False): return nd.distance_transform_edt(~m)<=n*K if m.any() else m
_sh,_po,_be,_gr=px.shift,px.poly,solid.bevel,solid.grit
def shift(m,dx,dy): return _sh(m,int(round(dx*K)),int(round(dy*K)))
def poly(w,h,*ps,t=.5): return _po(w,h,*[[(a*K,b*K) for a,b in p] for p in ps],t=t)
def bevel(m,wid=6.):
    d=np.minimum(nd.distance_transform_edt(m),wid*K); d=nd.gaussian_filter(d,.7*K); gy,gx=np.gradient(d); n=np.stack([-gx,gy,np.full(m.shape,.62)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def grit(no,amt,seed=1,s=1.2): return _gr(no,amt*K*.9,seed,s*K)
def ink(img,hit,p,col='07050a',step=.09,n=2):
    z=np.where(hit,p[...,2],-9); e=np.zeros_like(hit)
    for a in(0,1):
        for q in(1,-1): e|=hit&((np.roll(z,q,a)-z)>step)
    put(img,grow(e,.6)&hit,col); put(img,grow(hit,n)&~hit,col)
def spark(img,x,y,x2,y2,col):
    im=Image.fromarray(img); ImageDraw.Draw(im).line([(x*K,y*K),(x2*K,y2*K)],fill=col,width=int(1.6*K)); img[:]=np.array(im)
N=256*K; X,Y=grid(N,N); X=X/K; Y=Y/K
def flames(cx,cy,r,amp,seed,n):
    g=np.random.default_rng(seed); a=np.arctan2(Y-cy,X-cx)/(2*np.pi)*n%n; L=(g.random(n)**1.7)*amp+amp*.16; i=np.floor(a).astype(int)%n; f=a%1; return r+np.maximum(L[i]*(1-f)**2.3,L[(i+1)%n]*f**2.3)
FIRE=['5a1216','a8281a','e0561e','f79a34','ffd872','fff8dc']; COLD=['241f4c','4a3f96','7a70cc','aaa6ee','dcdcff','ffffff']
def sky(cols,cx=128,cy=128,k=190.): return ramp(np.clip(1.08-np.hypot(X-cx,Y-cy)/k,0,1),cols,.9)
def eclipse(img,cx,cy,r,amp,seed=4,n=72,split=False,disc='060308'):
    D=np.hypot(X-cx,Y-cy); C=np.maximum(flames(cx,cy,r,amp,seed,n),flames(cx,cy,r,amp*.55,seed+9,n*2+7)); v=np.clip((C-D)/np.maximum(C-r,1),0,1); f=D<C
    a=ramp(v,FIRE,.7); 
    if split: a=np.where((X<cx)[...,None],a,ramp(v,COLD,.7))
    img[f]=a[f]; put(img,D<r,disc); return D
# 1 the helm ------------------------------------------------------------------------------
def helm():
    def body(q):
        q=q.copy(); q[...,0]=np.abs(q[...,0]); x,y,z=q[...,0],q[...,1],q[...,2]
        d=smin(ell(q,(0,.2,-.02),(.46,.46,.5)),ell(q,(0,-.22,.06),(.36,.62,.44)),.1)
        brow=np.clip(1-np.abs(y-(.07+.24*x))/.055,0,1); d=d-.05*np.minimum(brow*2,1)*(z>0)
        d=d-.035*(x<.03)*(y>.06); d=d-.03*np.minimum(np.clip(1-np.abs(x-.0)/.05,0,1)*2,1)*(y<=.08)*(z>0)
        g=np.where((y<-.2-.0*x)&(x>.1)&(x<.29)&(y>-.56+.5*x),np.abs((x-.1)%.055-.0275),1.); d=d+.03*np.clip(1-g/.011,0,1)*(z>0)
        d=d+.02*np.clip(1-np.abs(y-(-.13+.2*x))/.012,0,1)*(z>0)*(x>.05)
        for a,b in((.4,.2),(.2,.42),(.33,.33)): pass
        return d
    def f(p):
        q=rot(p,'x',-.12); d=body(q); a=q.copy(); a[...,0]=np.abs(a[...,0]); x,y,z=a[...,0],a[...,1],a[...,2]
        eye=np.maximum(np.maximum(np.abs(y-(-.03+.26*x))-.05*np.clip(1.15-x*1.2,0,1),np.abs(x-.2)-.135),.05-z); d=np.maximum(d,-eye)
        h=horn(a,[(.36,.27,0),(.78,.2,.05),(.86,.62,.1),(.66,.98,.16)],.135,.012); h=h+.006*np.sin((a[...,1]*1+a[...,0]*.4)*62); return smin(d,h,.025)
    hit,no,p,ao=march(f,N,1.12); q=rot(p,'x',-.12); x,y,z=np.abs(q[...,0]),q[...,1],q[...,2]
    img=sky(['07060d','0e0d1c','1a1732','2b2450']); eclipse(img,128,118,92,30,11,80,True)
    no=grit(no,.16); w,c=light(no,ao,(-.93,.42,.02),(.95,.3,.0),spec=40); shade(img,hit,w*1.12,c*1.12,STEEL_W,STEEL_C)
    hm=hit&((x>.44)|((y>.42)&(x>.3)))&(y>.16); shade(img,hm,w,c,BONE_W,BONE_C); tr=hit&(z>0)&((np.abs(y-(.07+.24*x))<.052)&(x<.5)|((x<.034)&(y>.06))); m=tr&(p[...,0]<0); put(img,m,ramp(w*1.05,GOLD,.5)); put(img,tr&~m,ramp(c*1.02,['14102a','3a2f6a','6c5cb0','a79ae0','d8d2ff','ffffff'],.5))
    ink(img,hit,p); eye=hit&(np.abs(y-(-.03+.26*x))<.052*np.clip(1.15-x*1.2,0,1))&(np.abs(x-.2)<.135)&(z>0)&(z<.42); eye|=(np.abs(y-(-.03+.26*x))<.045)&(np.abs(x-.2)<.12)&hit
    put(img,eye,'050308'); core=eye&(np.abs(y-(-.03+.26*x))<.026)&(np.abs(x-.19)<.1); g=grow(core,2)&eye; gg=grow(eye,3)&hit; put(img,gg&~eye&(X<128),'a8281a'); put(img,gg&~eye&(X>=128),'4a3f96'); put(img,g&(X<128),'f79a34'); put(img,g&(X>=128),'aaa6ee'); put(img,core&(X<128),'fff0b0'); put(img,core&(X>=128),'ffffff'); return img
# 2 the skull that ate the sun -----------------------------------------------------------------
def skull():
    def f(p):
        q=rot(p,'x',-.05); a=q.copy(); a[...,0]=np.abs(a[...,0]); x,y,z=a[...,0],a[...,1],a[...,2]
        d=smin(ell(a,(0,.24,-.05),(.5,.5,.56)),ell(a,(.23,-.12,.2),(.25,.13,.26)),.1); d=smin(d,box(a,(0,-.42,.17),(.19,.26,.2),.09),.09); b=rot(a-V(.2,.15,.4),'z',-.38); d=smin(d,ell(b,(0,0,0),(.23,.065,.13)),.04); d=np.maximum(d,-ell(a,(.42,-.26,.2),(.13,.17,.3)))
        d=np.maximum(d,-ell(a,(.215,.0,.5),(.165,.15,.3))); nose=np.maximum(np.maximum(-(y+.27),(y+.12)*1+x*1.9),.3-z); d=np.maximum(d,-nose)
        t=(y<-.33)&(y>-.56); d=d+.022*np.clip(1-np.abs((x+.03)%.075-.0375)/.012,0,1)*t+.03*np.clip(1-np.abs(y+.44)/.012,0,1)*(x<.2)
        cr=np.abs((x-.12)-.05*np.sin(y*24)-(y-.3)*.35); d=d+.014*np.clip(1-cr/.01,0,1)*(y>.36)*(q[...,0]>0)
        for P,r in(([(.33,.44,0),(.62,.56,0),(.72,.78,.05),(.6,1.02,.1)],.1),([(.42,.2,-.1),(.78,.18,-.1),(.95,.42,-.05),(.92,.66,0)],.085),([(.14,.6,.05),(.2,.76,.05),(.2,.86,.06),(.13,1.0,.08)],.07)): d=smin(d,horn(a,P,r,.008,11),.03)
        return d
    hit,no,p,ao=march(f,N,1.12); img=sky(['0a0407','1a080e','380e16','5c161c'],128,120); D=np.hypot(X-128,Y-112); C=flames(128,112,84,60,21,46); put(img,D<C,ramp(np.clip((C-D)/60,0,1),['380e16','5c161c','7e1f20'],1.))
    no=grit(no,.2,3); w,c=light(no,ao,(-.92,.45,.12),(.95,.28,.08),spec=40); shade(img,hit,w*1.1,c*1.1,BONE_W,BONE_C,.5,.04); hz=hit&(np.hypot(p[...,0],p[...,1]-.2)>.56)&(p[...,1]>.1); shade(img,hz,w*.8,c*.8,['0a0508','241018','4a1c1c','8a3a20','d07a30','ffc868'],['0a0812','1c1a34','383a68','6a70a8','a8b0dc','e8ecff'],.5,.04); ink(img,hit,p)
    for sx,cols in((-1,FIRE),(1,COLD)):
        cx=128+sx*.215/1.12*128; cy=128-.0*128; q=np.hypot((X-cx)/1.08,Y-cy); put(img,q<17.5,'050308'); C=flames(cx,cy,8.5,15,31+sx,20); m=q<C; put(img,m,ramp(np.clip((C-q)/7,0,1),cols,.4)); put(img,q<8.5,'050308')
        if sx>0: put(img,(q<8.5),cols[4]); put(img,(q<9)&(np.hypot(X-cx-4.5,Y-cy+2.5)<8),'0c0a1c')
    return img
# a sword along y, the point at +y
def sword(p,L=1.15,w=.085,t=.035,guard=.27):
    x,y,z=np.abs(p[...,0]),p[...,1],p[...,2]; k=np.clip((L-y)/.34,0,1); ww=w*(.8+.2*np.clip(1-y/L,0,1))*np.minimum(k,1)
    bl=(x/np.maximum(ww,.004)+np.abs(z)/t-1)*t*.62; bl=np.maximum(np.maximum(bl,y-L),-y); bl=bl+.006*np.clip(1-x/.014,0,1)*(y<L*.6)
    cy=y+.02-.35*x*x*2.2; g=np.maximum(np.maximum(np.abs(cy)-.036+.02*x,np.abs(z)-.055),x-guard); g=np.minimum(g,ball(np.stack([x,y-.05,z],-1),(guard,0,0),.05))
    h=np.maximum(np.hypot(x,z)-.036-.006*np.sin(y*90),np.abs(y+.19)-.17); pm=ell(np.stack([x,y,z],-1),(0,-.41,0),(.07,.07,.05)); return np.minimum(bl,np.minimum(g,np.minimum(h,pm)))
def drawsword(img,f,pos,steel=(BLADE_W,STEEL_C),scale=1.12,wl=(-.75,.45,.5),cl=(.8,.2,.4),n=2):
    hit,no,p,ao=march(f,N,scale); w,c=light(no,ao,wl,cl,spec=14); q=pos(p); shade(img,hit,w*1.12,c*1.12,*steel,.5); hd=hit&(q[...,1]<.0); y=q[...,1]; put(img,hd,ramp(np.maximum(w,c),GOLD,.5)); put(img,hd&(y<-.05)&(y>-.35),ramp(np.maximum(w,c)*.9,RED,.5)); ink(img,hit,p,n=n); return hit
# 3 the parry --------------------------------------------------------------------------------------
def parry():
    img=sky(['07060d','130a14','2c0f1a','4e151e']); eclipse(img,128,112,70,30,14,64,True); R=np.random.default_rng(4)
    for a,sg in((.72,-1),(-.72,1)):
        pos=lambda p,a=a,sg=sg:rot(rot(p-V(0,.14,.12*sg),'z',a),'y',.55*sg)+V(0,.8,0)
        drawsword(img,lambda p:sword(pos(p),1.72,.13,.095,.3),pos)
    cx,cy=128,112; u=(X-cx)*.97+(Y-cy)*-.24; v=(X-cx)*.24+(Y-cy)*.97; k=np.arctan2(v,u); d=np.hypot(u,v); g=np.random.default_rng(9)
    def star(z,o):
        st=((np.abs(u)/(116*z))**.8+(np.abs(v)/(4.2+o))**.8<1)|((np.abs(u)/(4.2+o))**.8+(np.abs(v)/(74*z))**.8<1)|(d<12+o)
        for a,l,wd in((.62,58,.07),(-.5,46,.08),(2.35,40,.08),(-2.2,64,.06),(1.2,34,.07),(-1.15,30,.08),(2.9,36,.07)): q=np.abs((k-a+np.pi)%(2*np.pi)-np.pi); L=l*z+o; st|=(q*np.maximum(d,1)<(wd*18+o*.8)*(1-d/L)**1.0)&(d<L)
        return st
    for z,o,col in((1.06,9,'7a1a18'),(1.03,6,'e0561e'),(1.,3,'ffc85a'),(.93,0,'ffffff')): put(img,star(z,o),col)
    for _ in range(46):
        a=R.random()*6.283; r=R.uniform(26,104); l=R.uniform(3,11); spark(img,cx+np.cos(a)*r,cy+np.sin(a)*r*.95,cx+np.cos(a)*(r+l),cy+np.sin(a)*(r+l)*.95,rgb(['ffd872','fff8dc','f79a34'][R.integers(3)]))
    return img
# 4 the pulse --------------------------------------------------------------------------------------
def pulse():
    img=sky(['08050a','14080f','2a0c16','471220'],128,120); D=eclipse(img,128,104,66,26,6,60)
    line=[(0,168),(30,168),(38,156),(47,184),(56,168),(76,168),(86,176),(100,168)]; line2=[(156,168),(170,176),(180,168),(198,168),(207,146),(219,190),(228,168),(256,168)]
    def seg(ps,w): im=Image.new('L',(N,N)); ImageDraw.Draw(im).line([(a*K,b*K) for a,b in ps],fill=255,width=int(w*K),joint='curve'); return np.array(im)>=128
    for w,col in((13,'2a0c16'),(9,'a81c28'),(5.5,'ff5a48'),(2.4,'fff4e4')): put(img,seg(line,w)|seg(line2,w),col)
    pos=lambda p:rot(p,'y',.16)+V(0,.36,0); drawsword(img,lambda p:sword(pos(p),1.36,.15,.11,.35),pos,wl=(-.8,.3,.35),cl=(.9,.1,.2)); return img
# 5 the letter -------------------------------------------------------------------------------------
def letter():
    F=lambda *p:poly(N,N,*p); Z=lambda *p:[(a*2+6,b*2+2) for a,b in p]
    M=F(Z((30,20),(37,14),(50,14),(50,106),(43,116),(30,106)))|F(Z((22,22),(32,12),(74,12),(92,28),(92,46),(76,62),(48,62),(48,22)))&~F(Z((56,24),(69,24),(76,31),(76,43),(67,51),(56,51)))|F(Z((48,54),(80,54),(101,72),(101,96),(80,114),(22,114),(32,102),(48,102)))&~F(Z((56,66),(75,66),(84,74),(84,92),(73,101),(56,101)))|F(Z((22,22),(32,12),(40,12),(40,30)))|F(Z((18,60),(30,54),(30,70)))
    img=sky(['0a0407','20080d','4a0f17','7c1a20']); eclipse(img,128,128,96,24,17,84,False,'12060a'); q=Y-(172-X*.36); up=shift(M&(q<-2),7,-6); dn=shift(M&(q>2),-7,6); A=up|dn
    put(img,grow(shift(A,5,7),2),'060205'); n1=np.where(up[...,None],bevel(up,9),bevel(dn,9)); g=np.random.default_rng(3); n1=n1+(nd.gaussian_filter(g.normal(0,1,(N,N)),1.4)*.22)[...,None]*V(1,.6,0); n1/=np.linalg.norm(n1,axis=-1,keepdims=True)
    w,c=light(n1,np.ones((N,N)),(-.6,.62,.5),(.75,-.35,.35),spec=10); put(img,grow(A,3),'060205'); shade(img,A,w*1.0,c*.9,BLADE_W,STEEL_C,.6,.1)
    s=np.abs(q-.0); r=np.clip(1-np.abs(X-128)/126,0,1)**.65
    for k,col in((13,'a8281a'),(9,'f79a34'),(5.5,'ffe9a0'),(3,'ffffff')): put(img,s<r*k*.62,col)
    for _ in range(50):
        a=g.uniform(-1,1); x=128+a*118; y=172-x*.36+g.normal(0,1)*17; l=int(g.integers(2,8)); col=rgb(['ffd872','fff8dc','f79a34'][g.integers(3)])
        spark(img,x,y,x+l,y-l*.36,col)
    return img
R={'1':('1_mu_giap',helm),'2':('2_so_nuot_nhat_nguyet',skull),'3':('3_do_don',parry),'4':('4_nhip_kiem',pulse),'5':('5_chu_B_thep',letter)}
if __name__=='__main__': n,f=R[sys.argv[2]]; im=Image.fromarray(f()).resize((512,512),Image.LANCZOS); im.save(f'{sys.argv[1]}/logo_{n}.png'); print(n,im.size)
