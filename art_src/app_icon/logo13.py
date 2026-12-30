"""Two more spares, unlike the rest: the skull-beaked crow on a dead man's sword (blood red), the iron hand that closes on the sun (cold steel, gold)."""
import sys
from logo12 import *
CR=('0a0c16','161a2a','262e46','3c4a68','5e7090','94a6c0','dfe8f2'); TE=('060b12','12202e','243e54','44687e','78a0b0','b6d4d8','f2fcfa'); RD=('08040a','1c0810','400c18','781422','b8262c'); GO=('2a1204','6a3208','b8680e','eeA62a','ffdc7a','fff6d2')
def field(p,cx,cy,cols,rays,r=200,seed=21):
    n=fbm(p.X,p.Y,seed,46); D=np.hypot(p.X-cx,p.Y-cy); A=np.arctan2(p.Y-cy,p.X-cx); grad(p,FULL,np.clip(1.04-D/r+(n-.5)*.55-.1*np.abs(((A*rays/np.pi)%2)-1),0,.99),cols,1.1)
def sun(p,cx,cy,r,cols,seed=4,k=1.,core=INK,N=80):
    A=np.arctan2(p.Y-cy,p.X-cx); D=np.hypot(p.X-cx,p.Y-cy); q=np.random.default_rng(seed).random(N); t=(A/(2*np.pi)*N)%N; f=np.abs((t%1)-.5)*2; L=(5+26*q[np.floor(t).astype(int)%N]**2)*(1-f)**.75*k
    for z,c in zip((1.,.68,.4,.2),cols): put(p,(D>=r)&(D<r+3+L*z),c)
    put(p,D<r+2.4,W); put(p,D<r,core); return D
def feather(p,x,y,a,l,w,R=CR,dark=0.,seed=3,cold='b8262c'):
    q=[(0,-w*.3),(l*.25,-w*.62),(l*.7,-w*.55),(l*.93,-w*.2),(l,0),(l*.9,w*.32),(l*.6,w*.6),(l*.2,w*.5),(0,w*.3)]; m=P(p,[(x+u*np.cos(a)-v*np.sin(a),y+u*np.sin(a)+v*np.cos(a)) for u,v in q],s=True); u=(p.X-x)*np.cos(a)+(p.Y-y)*np.sin(a); v=-(p.X-x)*np.sin(a)+(p.Y-y)*np.cos(a); e=((np.abs(((u-np.abs(v)*1.2)%5)-2.5)<.7)&(np.abs(v)>1)).astype(np.float32); relief(p,m,R,3.5,.08,seed,eng=e*.55,o=1,dark=dark,cold=cold); put(p,m&(np.abs(v)<.7)&(u>2)&(u<l*.85),R[5] if dark<.2 else R[3]); return m
def crow():
    p=Pic(256,256); field(p,150,96,RD,24); g=np.random.default_rng(12); D=sun(p,152,92,60,('781422','c22c2c','f0603a','ffc08a'),6,1.); n=fbm(p.X,p.Y,9,18); put(p,(D<56)&(np.abs(n-.5)<.018),'4a0e18'); put(p,(D<56)&(np.abs(n-.5)<.007),'c22c2c')
    for i in range(9):   # far birds
        x,y=g.uniform(8,60),g.uniform(14,60)
        if i>4: x=256-x*.8
        w=g.uniform(4,8); put(p,P(p,[(x-w,y-w*.45),(x-w*.4,y-w*.5),(x,y),(x+w*.4,y-w*.5),(x+w,y-w*.45),(x+w*.35,y-w*.1),(x,y+w*.35),(x-w*.35,y-w*.1)]),INK)
    h=p.Y>232-14*np.exp(-((p.X-128)/46)**2)+np.sin(p.X*.21)*2+(n-.5)*8; 
    for x,l,a in((34,44,-.22),(58,58,.12),(206,56,-.1),(228,40,.25),(84,34,-.3),(184,30,.3)):
        z=lambda Q:tr(Q,x,240,1.,a); b=P(p,z([(-3,0),(-3,-l),(3,-l),(3,0)])); gd=P(p,z([(-10,-l-3),(10,-l-3),(10,-l+1),(-10,-l+1)])); gp=P(p,z([(-1.8,-l-15),(1.8,-l-15),(1.8,-l),(-1.8,-l)])); m=b|gd|gp|disc(p,*z([(0,-l-17)])[0],3.2); put(p,m,INK); put(p,m&~shift(m,-1,0)&(p.X<150)|m&~shift(m,1,0)&(p.X>=150),'b8262c')
    b=P(p,[(120,150),(136,150),(136,236),(120,236)]); relief(p,b,TE,7,.12,5,amb=.05,cold='c22c2c'); put(p,b&(np.abs(p.X-128)<1.4),TE[1])
    for i,gl in enumerate(('101111','110101','011110','111001')):
        for c,t in enumerate(gl):
            if t=='1': X,Y=128+(c%2)*3-2,174+i*13+(c//2)*3; p.a[Y:Y+2,X:X+2]=c3('ff7a4a')
    gd=P(p,[(72,146),(78,136),(92,141),(128,144),(164,141),(178,136),(184,146),(178,156),(164,152),(128,158),(92,152),(78,156)]); relief(p,gd,BR,6,.2,3,eng=((np.abs(((p.X)%12)-6)<.8)&(np.abs(p.X-128)<44)&(np.abs(p.X-128)>12)).astype(np.float32),cold='c22c2c'); q=disc(p,128,149,7); relief(p,q,BR,5,.1,3,o=2); put(p,disc(p,128,149,3.6),'ff5a2a')
    for i in range(5): feather(p,176+i*3,128+i*3,.95-i*.09,74-i*5,12,dark=.12,seed=i)          # tail
    body=P(p,[(104,52),(130,54),(160,74),(184,104),(192,130),(176,142),(150,144),(122,140),(100,122),(88,96),(86,70)],s=True); relief(p,body,CR,16,.14,7,cold='b8262c',o=3)
    for r_ in range(6):      # the breast, small feathers in rows
        for c in range(5): x=96+c*11+r_*5; y=132-r_*3-c*1 ; x,y=100+c*9-r_*1.5,84+r_*9+c*2; feather(p,x,y,1.75-c*.12,15,9,dark=.05+.04*r_,seed=c+r_)
    for i in range(10): t=i/9; feather(p,150+t*24,92+t*34,.62+.22*(1-t),66-20*t,11,dark=.18,seed=i)       # long feathers of the wing
    for r_,(N,l,w,x0,y0,x1,y1) in enumerate(((9,36,10,136,84,166,128),(8,26,10,126,74,150,118),(7,18,9,118,66,138,104))):
        for i in range(N): t=i/(N-1); feather(p,x0+(x1-x0)*t,y0+(y1-y0)*t,.45+.45*t,l,w,dark=.10-.05*r_,seed=i+r_)
    for r_ in range(3):
        for i in range(9): t=i/8; feather(p,170-t*56-r_*5,100-t*50+r_*7,.80-t*.12+r_*.05,24,9.5,dark=.12-.04*r_,seed=i+r_)     # nape and back
    for i in range(11): t=i/10; feather(p,94+t*38,74-16*np.sin(t*np.pi)*.4+t*4,1.9-t*1.35,22+6*np.sin(t*np.pi),10,dark=0,seed=i)     # ruff
    for x in(112,142):
        lg=P(p,[(x+4,132),(x+12,132),(x+5,142),(x+3,142)]); relief(p,lg,CR,4,.1,3,dark=.2)
        for d in(-8,0,8): t=P(p,[(x+3,138),(x+6,140),(x+d+5,150),(x+d+2,156),(x+d,149)],s=True); relief(p,t,BO,3,.1,3,dark=.12,o=2,cold='b8262c')
    lo=P(p,[(92,74),(70,80),(48,92),(36,104),(56,98),(78,92),(96,88)]); relief(p,lo,BO,5,.2,6,dark=.2,cold='b8262c'); up=P(p,[(98,30),(116,36),(124,52),(118,70),(104,80),(84,78),(64,80),(44,88),(28,106),(22,112),(24,94),(36,72),(56,54),(76,40)],s=True); X=p.X; en=((np.abs(p.Y-(72-(X-40)*.16+np.sin(X*.9)*.8))<.8)&(X<86)&(X>32)|(np.abs(np.hypot(X-108,p.Y-46)-9)<.7)).astype(np.float32); relief(p,up,BO,12,.24,5,eng=en,o=4,cold='c22c2c')
    so=P(p,[(80,58),(90,50),(103,52),(106,61),(98,70),(86,69)],s=True); put(p,grow(so,2),BO[1]); put(p,so,INK); e=disc(p,93.5,60,4.2); p.glow(e*1.,['ff7a3a','c22c2c'],(3,9),(.9,.5)); put(p,e,'ffb060'); put(p,disc(p,92.6,59,2.1),W); no=P(p,[(50,66),(62,59),(64,63),(54,70)]); put(p,grow(no,1),BO[2]); put(p,no,INK); crack(p,up,104,34,1.7,34,8,c='2a1216',lit_=1); crack(p,up,74,46,2.4,30,5,c='2a1216',lit_=1)
    # what it carries: the last thread of light
    for i in range(26): y=103+i*2.1; x=33+np.sin(i*.55)*1.4; put(p,disc(p,x,y,1.5),INK); put(p,(np.abs(p.X-x)<1.1)&(np.abs(p.Y-y)<.8),'ffdca0' if i%2 else 'e2944e')
    sun(p,33,170,11,('c22c2c','f0603a','ffa860','ffe0a0'),9,.42,N=26); p.glow(disc(p,33,170,13)*1.,['ff8a4a','c22c2c'],(5,14),(.2,.3)); put(p,disc(p,33,170,11),INK)
    grad(p,h,np.clip(.75-(p.Y-214)/44+(n-.5)*.7,0,.99),('08040a','1c0810','400c18','781422'),1.2); put(p,h&~shift(h,0,1),'f0603a')
    for _ in range(80): x,y=int(g.integers(256)),int(g.integers(20,250)); p.a[y,x]=c3(('f0603a','b8262c','781422')[int(g.integers(3))])
    return p
def bez(a,b,c,d,t): return tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*d[i] for i in(0,1))
def finger(p,pts,w,seed,dark=0.,segs=(0,.30,.56,.78,1.)):
    """plates that lap over one another, then a claw"""
    f=lambda t:bez(*pts,t)
    def at(t,s): x,y=f(t); u=f(min(t+.01,1)); v=f(max(t-.01,0)); a=np.arctan2(u[1]-v[1],u[0]-v[0]); return x-np.sin(a)*s,y+np.cos(a)*s
    for i in range(len(segs)-2,-1,-1):
        a,b=segs[i],segs[i+1]; tip=i==len(segs)-2; a_=max(0,a-(.05 if i else 0)); L=[];R=[]; W0=w*(1-.36*a); W1=w*(1-.36*b)
        for k in range(9):
            t=a_+(b-a_)*k/8; s=(W0*(1-k/8)**.8+.2) if tip else W0+(W1-W0)*k/8+(1.8 if k>=7 else 0)+(1.2 if k==0 else 0); L.append(at(t,-s)); R.append(at(t,s))
        m=P(p,L+R[::-1]); relief(p,m,GO+('ffffff',) if tip else TE,w*.62,.13,seed+i,dark=dark+(.12 if tip else 0),o=2,cold='1f7f86')
        if not tip:
            for s in(-.5,.5): x,y=at(b-.045,s*W1*1.1); put(p,disc(p,x,y,1.9),INK); put(p,disc(p,x,y,1.2),GO[4])
            c=P(p,[at(a+.06,-.8),at(b-.09,-.6),at(b-.09,.6),at(a+.06,.8)]); put(p,c&m,GO[3]); put(p,shift(c,1,1)&m&~c,TE[1])
def hand():
    p=Pic(256,256); field(p,128,98,('04070c','081420','0d2836','15485a','2a7480'),22); cx,cy=128,98; g=np.random.default_rng(7); n=fbm(p.X,p.Y,9,20)
    for i in range(16):   # shafts of light
        a=i*np.pi/8+.2; q=P(p,[(cx,cy),(cx+np.cos(a-.045)*220,cy+np.sin(a-.045)*220),(cx+np.cos(a+.045)*220,cy+np.sin(a+.045)*220)]); p.a[q&(D4>0)]*=1.6
    finger(p,((104,170),(70,120),(74,44),(108,24)),12,3,.16); finger(p,((152,170),(186,120),(182,44),(148,24)),12,5,.16)
    D=sun(p,cx,cy,50,('b8680e','eeA62a','ffdc7a','fff6d2'),8,1.15); r=D/50; grad(p,D<50,np.clip(.1+.9*r**3+(n-.5)*.35,0,.99),('0a0608','1a0a08','3a1608','8a4a0e'),1.); v=np.abs(n-.5); put(p,(D<49)&(v<.03),'6a3208'); put(p,(D<49)&(v<.017),'eeA62a'); put(p,(D<49)&(v<.007),W); k=(D<49)&(v<.017); p.glow(k*1.,['eea62a','6a3208'],(2,7),(.35,.3))
    ch=[(cx+s*(44+i*7),214+i*5+ (i**2)*.5*(1 if s>0 else .4)) for s in(-1,1) for i in range(9)]
    for i,(x,y) in enumerate(ch):      # the chain it broke
        m=(np.hypot((p.X-x)/(5.4 if i%2 else 2.6),(p.Y-y)/4.2)<1); q=m&~(np.hypot((p.X-x)/(2.9 if i%2 else .1),(p.Y-y)/1.9)<1); relief(p,q,TE,2.5,.1,3,o=2,dark=.05,cold='1f7f86')
    fa=P(p,[(98,262),(94,226),(158,226),(162,262)]); relief(p,fa,TE,12,.16,4,dark=.12,eng=(np.abs(((p.Y)%9)-4.5)<.8)*1.,cold='1f7f86')
    cu=P(p,[(78,232),(72,206),(88,214),(96,196),(108,208),(128,192),(148,208),(160,196),(168,214),(184,206),(178,232),(160,242),(128,246),(96,242)]); en=((np.abs(np.hypot((p.X-128)*.55,p.Y-196)-34)<.9)|(np.abs(np.hypot((p.X-128)*.55,p.Y-196)-40)<.8)|(np.abs(np.abs(p.X-128)-20-(p.Y-214)*.3)<.7)&(p.Y<230)).astype(np.float32); relief(p,cu,TE,9,.16,6,eng=en,o=4,cold='1f7f86'); ed=cu&~shift(cu,0,3)&(p.Y<222); put(p,ed,GO[3]); put(p,cu&~shift(cu,0,1)&(p.Y<222),GO[5]); q=disc(p,128,220,8); put(p,grow(q,3),INK); sun(p,128,220,5,('b8680e','eeA62a','ffdc7a','fff6d2'),3,.22,N=16)
    pa=P(p,[(92,196),(90,176),(104,160),(128,154),(152,160),(166,176),(164,196),(148,208),(128,196),(108,208)],s=True); relief(p,pa,TE,12,.16,7,eng=((np.abs(np.hypot(p.X-128,p.Y-206)-24)<.9)|(np.abs(np.hypot(p.X-128,p.Y-206)-38)<.9)).astype(np.float32),cold='1f7f86',o=3)
    finger(p,((94,192),(36,176),(22,104),(74,80)),14,11); finger(p,((162,192),(220,176),(234,104),(182,80)),14,13); finger(p,((110,186),(76,176),(78,136),(108,112)),12.5,15); finger(p,((146,186),(180,176),(178,136),(148,112)),12.5,17); 
    for x,y in((74,80),(182,80),(108,112),(148,112)):
        for s in range(3): crack(p,(D<49),x+(4 if x<128 else -4),y,(0 if x<128 else np.pi)+(s-1)*.8,20,20+s+x,c='fff6d2',lit_=1)
        flare(p,x,y,16,col='fff6d2',tint='eea62a',k=.55)
    for x in(98,113,128,143,158): q=disc(p,x,181+abs(x-128)*.22,6.4); relief(p,q,TE,5,.08,3,o=2,amb=.05,cold='1f7f86'); put(p,P(p,[(x-2.4,180+abs(x-128)*.22),(x,168+abs(x-128)*.22),(x+2.4,180+abs(x-128)*.22)]),GO[4])
    flakes(p,44,lambda g,t:128+np.cos(g.uniform(0,6.28))*(60+t*70),lambda g,t:98-60-t*20+g.normal(0,40),5,('b8680e','eea62a','ffdc7a'),3.); return p
if __name__=='__main__': n,f={'1':('du_phong_1_qua_mo_so',crow),'2':('du_phong_2_ban_tay_sat',hand)}[sys.argv[2]]; a=np.clip(f().a,0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/{n}.png')
