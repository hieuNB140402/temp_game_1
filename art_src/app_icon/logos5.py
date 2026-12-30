import sys
from cellart import *
def sky(p,cx,cy,r,col='241a44',k=1.,seed=4): p.add(np.exp(-(np.hypot(p.X-cx,p.Y-cy)/r)**2)*(.3+fbm(p.X,p.Y,seed,50)),col,k)
def lit(p,m,base,warm='ffa050',cold='8f86ff',w=1,k=1.):
    p.cover(m,base); M=m>.5
    for n,s in((1,1.),(2,.45),(3,.2)): p.add((M&~shift(M,n,0)).astype(np.float32),warm,s*k); p.add((M&~shift(M,-n,0)).astype(np.float32),cold,s*k); p.add((M&~shift(M,0,n)).astype(np.float32),'fff0d8',s*k*.5)
def both(P): return [P,[(256-x,y) for x,y in P]]
# 1 the moth whose body is a sword ---------------------------------------------------------------
def moth():
    p=Pic(256,256); sky(p,128,118,120); up=smooth([(126,112),(112,78),(84,46),(48,28),(20,30),(12,44),(24,58),(18,72),(28,86),(24,100),(40,112),(74,122),(110,126)]); lo=smooth([(122,124),(92,126),(62,136),(48,156),(58,172),(54,190),(70,194),(72,212),(88,202),(100,180),(116,150)])
    W=np.maximum(p.poly(*both(lo)),0); U=p.poly(*both(up)); n=fbm(p.X,p.Y,3,22)
    for M,c in((W,'1a1026'),(U,'221430')):
        p.glow(M,['4a2a80','3a1a5a','2a1040'],(4,14,34),(.3,.3,.35)); lit(p,M,c,k=.95); X=np.abs(p.X-128); a=np.arctan2(p.Y-120,X); v=np.abs(((a*7)%1)-.5); p.add((v<.055)*M*np.exp(-X/110),'8a5a3a',.55); p.add(M*(n>.58)*np.exp(-X/80),'5a2a4a',.7)
        e=(M>.5)&~(nd.binary_erosion(M>.5,iterations=5)); f=(M>.5)&~(nd.binary_erosion(M>.5,iterations=8))&~e; p.add(f*((np.floor(p.Y/3)+np.floor(p.X/3))%2),'c87a3a',.6)
    for sx in(-1,1):
        for x,y,r,c in((58,66,17,'ff8a3a'),(44,164,9,'d0342e')):
            cx=128+sx*x; D=np.hypot(p.X-cx,p.Y-y); c2=c if sx<0 else('8f86ff' if r>10 else '6a5ce0'); p.glow(((D<r+2)&(D>r-1)).astype(np.float32),[c2]*3,(2,6,14),(.8,.6,.35)); p.cover((D<r-1).astype(np.float32),'020204'); p.add((np.abs(D-r)<1.3).astype(np.float32),'fff0d0' if sx<0 else 'eeeaff',1.5); t=np.arctan2(p.Y-y,p.X-cx); p.add((D>r+2)*(D<r+3+5*np.abs(np.sin(t*7)))*1.,c2,.9)
    for sx in(-1,1):
        P=smooth([(128+sx*2,64),(128+sx*12,40),(128+sx*30,24),(128+sx*44,22),(128+sx*31,28),(128+sx*15,44),(128+sx*5,66)]); a=p.poly(P); p.cover(a,'c08a5a' if sx<0 else '8a84c8')
    Q_=sword_poly(128,240,84,8.4,24,26); s=p.poly(*Q_); p.cover(grow(s>.5,2).astype(np.float32),'040208'); bl=p.poly(Q_[0]); hl=p.poly(*Q_[1:]); p.cover(bl*(p.X<128),'f6e8cc'); p.cover(bl*(p.X>=128),'8f8cc0'); p.cover(bl*(np.abs(p.X-128)<1),'5a4a5a'); p.cover(hl,'b06a2a'); p.add(hl*(p.X<127),'ffc870',.7); p.cover(p.poly(Q_[2])*(np.floor(p.Y/2)%2),'5a1c22'); d=np.abs(p.X-128)+np.abs(p.Y-85); p.cover((d<6)*1.,'2a0608'); p.add((d<4)*1.,'ff4a3a',1.3); p.glow((d<4)*1.,['ff4a3a','a8281a'],(3,9),(.6,.4)); return p
# 2 the candle that burns a blade -----------------------------------------------------------------------
def candle():
    p=Pic(256,256); sky(p,128,90,80,'5a1c10',.75); sky(p,128,150,150,'140e2a',.7,8); D=np.hypot(p.X-128,p.Y-84); a=np.arctan2(p.Y-84,p.X-128); R=p.poly(smooth([(128,16),(136,50),(150,82),(152,108),(140,130),(128,136),(116,130),(104,108),(106,82),(120,50)]))
    p.glow(R,['ffb050','e0561e','8c1720'],(4,12,34),(.6,.5,.4)); p.cover(R,'e0561e'); p.cover(p.poly(smooth([(128,30),(135,60),(146,88),(146,108),(136,126),(128,130),(120,126),(110,108),(110,88),(121,60)])),'ff9a3a'); I=p.poly(smooth([(128,42),(134,70),(141,94),(139,112),(128,124),(117,112),(115,94),(122,70)])); p.cover(I,'ffdf9a')
    s=p.poly(*sword_poly(128,46,112,4.6,13,14)); p.cover(grow(s>.5,1)*1.,'a8381a'); p.cover(s,'120408')
    body=p.poly([(98,150),(158,150),(162,236),(94,236)],smooth([(94,150),(104,142),(128,139),(152,142),(162,150),(160,164),(154,170),(150,190),(145,192),(141,172),(132,168),(126,206),(121,210),(116,204),(114,172),(106,170),(102,182),(97,180),(95,164)])); g=np.clip(1-(p.Y-140)/86,0,1); n=fbm(p.X,p.Y,6,26); p.cover(body,'0d0910'); p.add(body*(g**1.6)*(.55+n*.5),'c0482a',.95); lit(p,body*0,'000000')
    M=body>.5
    for q,k in((1,1.),(2,.5),(3,.25)): p.add((M&~shift(M,0,q))*np.exp(-np.abs(p.X-128)/40),'ffd890',k); p.add((M&~shift(M,q,0))*g,'ff9a50',k*.6); p.add((M&~shift(M,-q,0))*g,'8f86ff',k*.55)
    dr=[(smooth([(151,150),(155,158),(153,186),(150,194),(147,186),(147,158)])),(smooth([(122,146),(127,154),(125,202),(122,212),(119,202),(118,154)])),(smooth([(101,150),(105,156),(103,174),(101,181),(98,174),(97,156)]))]
    d=p.poly(*dr)*1.; p.cover(d,'9a1c24'); p.add((d>.5)&~shift(d>.5,1,0),'ff8a7a',.8); wk=((np.abs(p.X-128)<1.5)&(p.Y>128)&(p.Y<142))*1.; p.cover(wk,'080406'); base=p.poly(smooth([(58,236),(70,228),(128,224),(186,228),(198,236),(190,250),(128,255),(66,250)])); p.cover(base*(p.Y>226),'0c0910'); B=base>.5; p.add((B&~shift(B,0,1)),'c87a4a',.6); p.cover(((np.hypot(p.X-86,(p.Y-240)*1.2)<4)|(np.hypot(p.X-128,(p.Y-243)*1.2)<4)|(np.hypot(p.X-170,(p.Y-240)*1.2)<4))*1.,'8c1720')
    g=np.random.default_rng(4)
    for _ in range(26): x,y=int(g.normal(128,38)),int(g.uniform(14,150)); p.a[y:y+int(g.integers(1,3)),x:x+1]=c3(['ffd890','ff9a50','e0561e'][int(g.integers(3))])
    return p
# 3 the sun in chains --------------------------------------------------------------------------------------------
def chained(p=None):
    wide=p is not None; p=p or Pic(256,256); sky(p,128,128,130,'2a1a44'); b=ring(p,128,128,74,-.9,w=1.3,k=1.5,rays=1.3,spread=1.5); n=fbm(p.X,p.Y,5,30); D=np.hypot(p.X-128,p.Y-128); cr=np.abs(n-.5)<.012; p.add((D<70)*cr*np.exp(-D/60),'ff5a28',1.1); p.glow((D<70)*cr*1.,['e0561e','8c1720'],(2,7),(.5,.5))
    def link(cx,cy,ang,face,L=15,W=9):
        u=(p.X-cx)*np.cos(ang)+(p.Y-cy)*np.sin(ang); v=-(p.X-cx)*np.sin(ang)+(p.Y-cy)*np.cos(ang)
        if face: q=np.hypot(np.maximum(np.abs(u)-(L-W),0),v); m=(q<W)&(q>W-4.6)
        else: m=(np.abs(v)<2.6)&(np.abs(u)<L-2)
        m=m*1.; p.cover(grow(m>.5,1)*1.,'040306'); t=np.clip((128-cx)/110,-1,1); p.cover(m,'4a3a3e' if t>0 else '3a3a56'); M=m>.5; p.add(M&~shift(M,1,1),'ffb060' if t>-.15 else 'b0a8ff',1.); p.add(M&~shift(M,2,2),'c0743a' if t>-.15 else '6a62b8',.6); p.cover(M&~shift(M,-1,-1),'140c12')
    def chain(x0,y0,x1,y1,sag):
        N=int(np.hypot(x1-x0,y1-y0)/19); P=[(x0+(x1-x0)*t,y0+(y1-y0)*t+sag*4*t*(1-t)) for t in np.linspace(0,1,N+1)]
        for f in(0,1):
            for i in range(N):
                (a,c),(d,e)=P[i],P[i+1]
                if i%2==f: link((a+d)/2,(c+e)/2,np.arctan2(e-c,d-a),f==0)
    E=[(-14,30,270,222,-6),(270,38,-14,214,8),(-14,128,270,134,16)] if not wide else [(-330,-36,300,206,-14),(300,30,-330,250,16),(-330,104,300,136,26)]; [chain(*e) for e in E]
    k=p.poly(smooth([(100,128),(104,120),(152,120),(156,128),(156,160),(148,172),(128,178),(108,172),(100,160)])); D2=np.hypot(p.X-128,p.Y-116); sh=((D2<21)&(D2>14)&(p.Y<122))*1.
    for m,c in((sh,'6a6a86'),(k,'3a2a26')): p.cover(grow(m>.5,2)*1.,'040306'); p.cover(m,c); M=m>.5; [ (p.add(M&~shift(M,q,q),'ffc070',s),p.cover(M&~shift(M,-q,-q),'140a0c',.8*s)) for q,s in((1,1.),(2,.6),(3,.3)) ]
    kh=np.maximum((np.hypot(p.X-128,p.Y-141)<6.5)*1.,p.poly([(126,144),(130,144),(134,163),(122,163)])); p.glow(kh,['ffb050','e0561e','8c1720'],(2,7,16),(.7,.6,.5)); p.cover(kh,'fff0c8'); flare(p,*b,130); return p
# 4 the cathedral of swords ------------------------------------------------------------------------------------------
def cathedral(p=None):
    wide=p is not None; p=p or Pic(256,256); sky(p,128,120,150,'4a1420',1.1); sky(p,128,60,110,'2a1a4a',.9,9); b=ring(p,128,104,66,-1.57,w=1.2,k=1.45,rays=1.2,spread=1.4); g=np.random.default_rng(9)
    def blade(x,tip,w,col,k): 
        Q_=[[(x,tip),(x+w*.8,tip+w*3),(x+w,256),(x-w,256),(x-w*.8,tip+w*3)]]; m=p.poly(*Q_); p.cover(grow(m>.5,1)*1.,'030206'); p.cover(m,col); M=m>.5; f=np.clip(1-(p.Y-tip)/170,0,1); p.add((M&(p.X<x))*f,'c06a3a' if x<=128 else '5a50a0',.38*k); p.add((M&~shift(M,1,0))*f,'ffb060',.95*k); p.add((M&~shift(M,-1,0))*f,'9a92ff',.8*k); return m
    p.add(np.exp(-((p.Y-214)/46)**2),'7a2418',.55)
    for i,x in enumerate(range(-130,392,17) if wide else range(6,256,17)): blade(x+g.integers(-3,4),150+abs(x-128)*.25+g.integers(-10,12),4.5,'140a12',.35)
    for x,t,w in((34,132,7),(222,132,7),(60,104,8.5),(196,104,8.5),(88,70,10),(168,70,10))+(((-6,150,7.5),(262,150,7.5),(-52,172,7),(308,172,7),(-96,160,7.5),(352,160,7.5)) if wide else ()):
        blade(x,t,w,'0c0810',.75); y=t+w*7; c=p.poly([(x-w*2,y+3),(x-w*1.8,y-2),(x+w*1.8,y-2),(x+w*2,y+3)]); p.cover(c,'0c0810'); C=c>.5; p.add(C&~shift(C,0,1),'c07a4a',.7)
    blade(128,20,13,'0a070e',1.05); y=128; c=p.poly([(92,y+8),(96,y-4),(160,y-4),(164,y+8),(150,y+3),(106,y+3)]); p.cover(grow(c>.5,1)*1.,'030206'); p.cover(c,'120a10'); C=c>.5; p.add(C&~shift(C,0,1),'ffc070',.9)
    D=np.hypot(p.X-128,p.Y-154); a=np.arctan2(p.Y-154,p.X-128); r=(D<10)*1.; p.glow(r,['ffb050','e0561e','8c1720'],(2,6,16),(.7,.6,.5)); p.cover(r,'ffd890'); p.cover((D<10)*(np.abs(((a*4/np.pi)%1)-.5)<.1),'5a1c14'); p.cover((np.abs(D-6)<.8)*1.,'5a1c14')
    d=np.maximum(p.poly([(119,256),(119,206),(128,192),(137,206),(137,256)]),0); p.glow(d,['ffb050','e0561e','8c1720'],(2,8,24),(.7,.7,.6)); p.cover(d,'ffe0a0'); p.cover(d*(np.abs(p.X-128)<1),'8c3a1a')
    for x in(60,196,88,168): w=p.poly([(x-2.5,214),(x-2.5,196),(x,189),(x+2.5,196),(x+2.5,214)]); p.glow(w,['ffb050','a8281a'],(2,6),(.4,.3)); p.cover(w,'ffb860')
    p.cover((p.Y>248)*1.,'030206'); m=p.poly([(125,249),(125,241),(127,236),(126,233),(130,233),(129,236),(131,241),(131,249)]); p.cover(m,'050206'); return p
# 5 the broken mask --------------------------------------------------------------------------------------------------------
def mask5():
    p=Pic(256,256); sky(p,128,120,125,'2a1a48'); D=np.hypot(p.X-128,p.Y-118); n=fbm(p.X,p.Y,2,34)
    def f(q):
        x,y,z=np.abs(q[...,0]),q[...,1],q[...,2]; d=smin(ell(q,(0,.16,-.12),(.5,.55,.46)),ell(q,(0,-.32,-.06),(.32,.5,.42)),.14); d=smin(d,ell(np.stack([x,y,z],-1),(.24,-.08,.2),(.16,.12,.13)),.1); d=smin(d,ell(q,(0,-.02,.33),(.055,.2,.12)),.05); b=np.clip(1-np.abs(y-(.2+.1*x))/.05,0,1)*(z>0)*(x>.05); d=d-.03*b
        e=((x-.215)/.135)**2+((y-(.06+.25*(x-.2)))/.05)**2-1; d=np.maximum(d,-np.maximum(e*.04,.12-z)); m=((x)/.13)**2+((y+.5)/.018)**2-1; d=np.maximum(d,-np.maximum(m*.02,.1-z)); return np.maximum(np.maximum(d,-.02-z),-(d+.09)*0-9)
    n0=230; hit,no,q,ao=march(f,n0,1.,steps=90); w,c=lights(no,ao,(-.92,.4,.08),(.9,.2,-.05),spec=50); x0,y0=13,8; big=lambda a:np.pad(a,((y0,256-n0-y0),(x0,256-n0-x0)))
    H=big(hit); w=big(w); c=big(c); jag=128+18+10*np.sin(p.Y*.21)+7*np.sign(np.sin(p.Y*.37+1))+(p.Y-118)*.16; keep=H&(p.X<jag); lay=(w[...,None]*c3('f6d8b8')*.95+c[...,None]*c3('6a62c0')*1.1+c3('140c18')*.6); p.cover(grow(keep,2)*1.,'040308'); p.a=np.where(keep[...,None],lay,p.a)
    ck=keep&~(p.X<jag-2); p.add(ck,'ffb070',.9); L=lambda P,w_=1.: np.array(Image.fromarray(np.zeros((256,256),np.uint8)))
    im=Image.new('L',(256,256)); d=ImageDraw.Draw(im); [d.line(z,fill=255,width=1) for z in([(132,40),(118,62),(124,78),(106,96)],[(118,62),(100,58),(88,66)],[(146,150),(128,160),(120,178),(108,184)],[(106,96),(96,104)])]; k=(np.array(im)>0)&keep; p.cover(k*1.,'1a0a10'); p.add(shift(k,1,1)&keep,'fff0d8',.25)
    g=np.random.default_rng(7)
    for i in range(34):
        t=g.random()**.8; x=150+t*78+g.normal(0,4); y=118+(g.random()-.5)*(150-40*t)+(-16*t); r=(1-t)*8+1.6; a=g.uniform(0,6.28); P=[(x+np.cos(a+u)*r*v,y+np.sin(a+u)*r*v) for u,v in((0,1),(1.8,.8),(3.1,1.1),(4.6,.6))]; m=p.poly(P)>.5; s=c3('f0d0b0')*(.75-.5*t)+c3('6a62c0')*.35*t; p.a[grow(m,1)&~m]*=.3; p.a[m]=s*g.uniform(.45,1.); p.add(m&~shift(m,1,1),'fff0d8',.5*(1-t))
    for cx,cc,on in((102,'ff8a3a',1),(154,'d0342e',.9)):
        e=p.poly([(cx-13,107+(3 if cx<128 else -3)),(cx,102),(cx+13,107-(3 if cx<128 else -3)),(cx,113)]); 
        if cx<128: p.cover((((p.X-103)/17)**2+((p.Y-108)/8)**2<1)*1.,'020103')
        s=((np.hypot((p.X-cx),p.Y-108)<5.2)&(np.hypot(p.X-cx,p.Y-108)>3.2))*1.; p.glow(s,[cc,cc,'8c1720'],(2,6,18),(.8,.7,.5)); p.add(s,'fff0d0',1.8); p.cover((np.hypot(p.X-cx,p.Y-108)<3)*1.,'020103')
    return p
R={'1':('1_buom_kiem',moth),'2':('2_ngon_nen_luoi_kiem',candle),'3':('3_mat_troi_bi_xich',chained),'4':('4_thanh_duong_kiem',cathedral),'5':('5_mat_na_vo',mask5)}
if __name__=='__main__': n,f=R[sys.argv[2]]; pixels(f(),2,30).save(f'{sys.argv[1]}/logo_{n}.png'); print(n)
