"""Two spare marks as closely worked as the first: the one who ate the sun, and the hour that ran out."""
import sys
from logos10 import *
BO=('160c12','3c2628','6c4c40','a68264','d8b98e','f3e2bf','fffaf0')
sy=lambda q:[(256-x,y) for x,y in q]
def ground(p,cx,cy,rays=26,r=205,seed=21):
    n=fbm(p.X,p.Y,seed,44); D=np.hypot(p.X-cx,p.Y-cy); A=np.arctan2(p.Y-cy,p.X-cx); t=1.04-D/r+(n-.5)*.5-.12*np.abs(((A*rays/np.pi)%2)-1); w=np.clip(.5+(cx-p.X)/150,0,1); a=Pic(256,256); b=Pic(256,256); t=np.clip(t,0,.99); grad(a,FULL,t,['0a060c','190a12','33101a','5c1c18','8c3018'],1.1); grad(b,FULL,t,['08060e','110a1e','1e1238','341e5e','4e2c88'],1.1); p.a=np.where((w+D4*.5>.5)[...,None],a.a,b.a)
def skull():
    p=Pic(256,256); ground(p,128,150); cx=128; X=np.abs(p.X-cx); g=np.random.default_rng(3); n=fbm(p.X,p.Y,9,14)
    for i in range(70):      # what it breathes in
        a=g.uniform(0,6.28); r=g.uniform(74,150); x,y=cx+np.cos(a)*r,190+np.sin(a)*r*.9; l=g.uniform(3,11); q=P(p,[(x+np.sin(a)*.9,y-np.cos(a)*.9),(x+np.cos(a)*l,y+np.sin(a)*l),(x-np.sin(a)*.9,y+np.cos(a)*.9)]); put(p,q,('f4882e' if x<cx else '885ab8'))
    ho=[(88,92),(58,100),(28,86),(12,54),(16,10),(26,40),(44,60),(80,64)]; e=((np.abs(((np.hypot((X-20)*1.,p.Y-96)/6.2)%1)-.5)<.13)&(X>52)).astype(np.float32)
    for q,R in((ho,BO),(sy(ho),BO)): relief(p,P(p,q,s=True),R,9,.16,5,eng=e,o=4,dark=.12)
    sp=[(70,96),(50,112),(44,136),(56,126),(58,146),(72,130)]
    for q in(sp,sy(sp)): relief(p,P(p,q),BO,4,.2,6,dark=.2)
    jaw=[(70,138),(74,196),(92,230),(128,250),(164,230),(182,196),(186,138),(178,150),(175,190),(160,216),(128,227),(96,216),(81,190),(78,150)]; put(p,P(p,[(76,140),(180,140),(172,206),(128,232),(84,206)]),INK); relief(p,P(p,jaw),BO,9,.22,7,dark=.14,eng=((np.abs(((X+p.Y*.4)%13)-6.5)<.7)&(p.Y>214)).astype(np.float32),o=4)
    sx,sy_=128,187; D=np.hypot(p.X-sx,p.Y-sy_); A=np.arctan2(p.Y-sy_,p.X-sx); rr=np.random.default_rng(5).random(60); t=(A/(2*np.pi)*60)%60; f=np.abs((t%1)-.5)*2; L=(9+17*rr[np.floor(t).astype(int)%60]**1.6)*(1-f)**.7; in_=P(p,[(78,138),(178,138),(175,190),(160,216),(128,227),(96,216),(81,190)])
    for z,c in((1.,'8c2412'),(.72,'d04e18'),(.45,'f4882e'),(.22,'ffc466')): put(p,(D<20+L*z)&in_,c)
    p.glow((D<21)*1.,['ff9a4a','8c2412'],(4,12),(.25,.3)); put(p,D<21.5,W); put(p,D<19,INK); put(p,(D<18)&(np.abs(n-.5)<.03),'5a1a14'); put(p,(D<18)&(np.abs(n-.5)<.011),'f4882e')
    for i,x in enumerate((-35,-23,-11,0,11,23,35)): h=(17,9,8,7,8,5,17)[i]; b=224-abs(x)*.5; relief(p,P(p,[(cx+x-5,b+4),(cx+x-3.6,b-h*.5),(cx+x,b-h),(cx+x+3.6,b-h*.5),(cx+x+5,b+4)]),BO,3,.1,3,amb=.12,o=2)
    cr=[(128,34),(160,38),(186,60),(194,92),(186,112),(190,130),(178,146),(162,146),(156,162),(128,158),(100,162),(94,146),(78,146),(66,130),(70,112),(62,92),(70,60),(96,38)]; m=P(p,cr,s=True); en=((np.abs(np.hypot(X,p.Y-62)-13)<.9)|((np.abs(X)<.9)&(p.Y>78)&(p.Y<100))|((np.abs(X-34+(p.Y-60)*.1)<.8)&(p.Y>50)&(p.Y<84))|(np.abs(np.hypot(X-50,p.Y-132)-10)<.7)).astype(np.float32); relief(p,m,BO,18,.22,4,eng=en,o=4)
    q=disc(p,128,62,9); put(p,grow(q,2),BO[1]); put(p,q,'ff8a3a'); put(p,disc(p,128,62,6.5),INK)
    for i in range(8): a=i*np.pi/4; put(p,P(p,[(128+np.cos(a+.16)*16,62+np.sin(a+.16)*16),(128+np.cos(a)*22,62+np.sin(a)*22),(128+np.cos(a-.16)*16,62+np.sin(a-.16)*16)])&m,BO[1])
    for s in(-1,1):
        br=P(p,[(cx+s*6,104),(cx+s*30,84),(cx+s*60,78),(cx+s*62,88),(cx+s*34,97),(cx+s*8,114)]); so=P(p,[(cx+s*9,116),(cx+s*24,102),(cx+s*52,92),(cx+s*54,108),(cx+s*42,126),(cx+s*20,130)],s=True); put(p,grow(so,2),BO[1]); put(p,so,INK); relief(p,br,BO,4,.2,5,amb=.1,o=2); ey=P(p,[(cx+s*18,117),(cx+s*44,105),(cx+s*41,115),(cx+s*27,121)]); c='ff8a3a' if s<0 else 'b08aff'; p.glow(ey*1.,[c,c],(2,7),(.8,.5)); put(p,ey,c); put(p,ey&shift(ey,0,3),W); put(p,so&~shift(so,0,-2)&(p.Y>118),'8c2412' if s<0 else '3c245e')
        no=P(p,[(cx+s*1.5,126),(cx+s*9,142),(cx+s*8,148),(cx+s*1.5,143)]); put(p,grow(no,1),BO[2]); put(p,no,INK)
    for i,x in enumerate((-38,-26,-14.5,-4.6,4.6,14.5,26,38)):
        h=(25,9,8,7,7,4,9,25)[i]; w=(6.4,4.8,4.2,3.6,3.6,4.2,4.8,6.4)[i]; relief(p,P(p,[(cx+x-w,152),(cx+x-w*.7,155+h*.5),(cx+x+(1 if x<0 else -1),156+h),(cx+x+w*.7,155+h*.5),(cx+x+w,152)]),BO,3,.12,3,amb=.12,o=2)
    lt=m&(p.Y>124); p.a+=(lt*np.exp(-((p.Y-158)/13)**2)*np.exp(-(X/44)**2)*.38)[...,None]*c3('ff8a3a')
    k=crack(p,m,88,46,1.1,78,11,c='2a1216',lit_=1); crack(p,m,172,70,1.9,60,4,c='2a1216',lit_=1)
    flakes(p,26,lambda g,t:128+(g.choice([-1,1]))*(70+t*50),lambda g,t:200-t*60+g.normal(0,24),5,('d04e18','f4882e','ffc466','885ab8'),2.4); return p
def hour():
    p=Pic(256,256); cx=128; ground(p,128,120,30); X=np.abs(p.X-cx); U=p.Y<128; r=np.random.default_rng(6)
    for R_ in(112,104): D=np.hypot(p.X-cx,p.Y-128); m=(np.abs(D-R_)<(1.2 if R_==112 else .7)); put(p,m,'8c2412'); put(p,m&(p.X>cx),'5c3a8a')
    for i in range(60):
        a=i*np.pi/30; l=9 if i%5==0 else 4; q=P(p,[(cx+np.cos(a)*104+np.sin(a)*(1.6 if i%5==0 else .6),128+np.sin(a)*104-np.cos(a)*(1.6 if i%5==0 else .6)),(cx+np.cos(a)*(104-l),128+np.sin(a)*(104-l)),(cx+np.cos(a)*104-np.sin(a)*(1.6 if i%5==0 else .6),128+np.sin(a)*104+np.cos(a)*(1.6 if i%5==0 else .6))]); put(p,q,'d04e18' if np.cos(a)<0 else '885ab8')
    gl=smooth([(74,46),(70,70),(80,96),(108,118),(121,128),(108,138),(80,160),(70,186),(74,210),(182,210),(186,186),(176,160),(148,138),(135,128),(148,118),(176,96),(186,70),(182,46)],10); G=P(p,gl); put(p,grow(G,5),INK)
    q=Pic(256,256); n=fbm(p.X,p.Y,6,20); t=1.12-np.hypot(p.X-cx,p.Y-76)/62+(n-.5)*.4; a=Pic(256,256); grad(a,FULL,np.clip(t,0,.99),FI[:6],1.); b=Pic(256,256); t=1.05-np.hypot(p.X-cx,(p.Y-176)*1.1)/70+(n-.5)*.4; grad(b,FULL,np.clip(t,0,.99),VI[:5],1.); q.a=np.where(U[...,None],a.a,b.a); corona(q,cx,76,21,4,.45); D=np.hypot(p.X-cx,p.Y-76); put(q,(D<19)&(np.abs(n-.5)<.012),'8c2412')
    s=(p.Y>98+ (1-np.clip(X/50,0,1))*8+np.sin(p.X*.4)*.8)&U; grad(q,s,np.clip(.95-(p.Y-98)/46+(n-.5)*.5,0,.99),FI[2:],1.4); put(q,s&~shift(s,0,1),W)
    st=(X<1.7)&(p.Y>116)&(p.Y<196); put(q,st,'ffc466'); put(q,st&(p.Y>140),'f4882e'); put(q,st&(p.Y>160),'b68ce0'); put(q,st&(p.X<cx),W)
    for _ in range(60): x,y=int(cx+r.normal(0,3+0)),int(r.uniform(134,196)); q.a[y,x]=c3('ffd890' if y<158 else 'd8b8ff')
    hl=p.Y>196-22*np.exp(-(X/22)**2)+np.sin(p.X*.33)*1.2; 
    for x,h,a,c in((82,30,-.2,1),(94,38,.12,1),(106,24,-.1,0),(152,28,.1,0),(163,42,-.08,1),(175,28,.22,1)):
        z=lambda Q:tr(Q,x,206,1.,a); bl=P(q,z([(-2.4,0),(-2.4,-h),(2.4,-h),(2.4,0)])); gd=P(q,z([(-7,-h-2),(7,-h-2),(7,-h+1),(-7,-h+1)])); gp=P(q,z([(-1.4,-h-11),(1.4,-h-11),(1.4,-h-2),(-1.4,-h-2)])); pm=disc(q,*z([(0,-h-12)])[0],2.4); m=bl|gd|gp|pm; put(q,grow(m,1),INK); put(q,bl,ST[4]); put(q,bl&~shift(bl,2,0),ST[6]); put(q,gd|pm,BR[4]); put(q,gp,BR[2])
    grad(q,hl,np.clip(.98-(p.Y-172)/44+(n-.5)*.6,0,.99),('110920','221436','3c245e','5c3a8a','885ab8','ecd6ff'),1.2); put(q,hl&~shift(hl,0,1),'ecd6ff')
    f=177; kn=P(q,[(cx-8,f),(cx-7,f-13),(cx-9,f-20),(cx-4,f-24),(cx-4,f-29),(cx-7,f-35),(cx-3,f-31),(cx+3,f-31),(cx+7,f-35),(cx+4,f-29),(cx+4,f-24),(cx+9,f-20),(cx+7,f-13),(cx+8,f),(cx+2,f),(cx,f-10),(cx-2,f)])|P(q,[(cx+10,f-19),(cx+12,f-19),(cx+13,f+2),(cx+11,f+2)])|P(q,[(cx+7,f-18),(cx+15,f-18),(cx+15,f-16),(cx+7,f-16)]); put(q,grow(kn,1),'b68ce0'); put(q,kn,INK); put(q,kn&~shift(kn,0,1),'ffc466')
    p.a[G]=q.a[G]; i1=G&~nd.binary_erosion(G,iterations=2); put(p,i1&(p.X<cx),'ffc466'); put(p,i1&(p.X>=cx),'b68ce0'); hi=nd.binary_erosion(G,iterations=5)&~nd.binary_erosion(G,iterations=7)&(p.X<cx-26)&((p.Y<92)|((p.Y>164)&(p.Y<190))); put(p,hi,W); hi=nd.binary_erosion(G,iterations=4)&~nd.binary_erosion(G,iterations=5)&(p.X>cx+30)&((p.Y<80)|(p.Y>176)); put(p,hi,'ecd6ff'); k=crack(p,G,180,60,2.4,34,12,c=W,lit_=1); None
    for s in(-1,1):    # the posts are swords, points down
        x=cx+s*70; bl=P(p,[(x-6,72),(x+6,72),(x+6,196),(x,214),(x-6,196)]); relief(p,bl,ST,6,.12,5+s,amb=.12,o=3); put(p,bl&(np.abs(p.X-x)<1.1)&(p.Y<184),ST[1]); put(p,bl&(np.abs(p.X-x-1.6)<.6)&(p.Y<184),ST[6])
        for y in range(88,180,15): put(p,P(p,[(x-3,y),(x,y-4),(x+3,y),(x,y+4)])&bl&(np.abs(np.abs(p.X-x)+np.abs(p.Y-y)*.75-2.6)<.8),'d04e18' if s<0 else '885ab8')
        gd=P(p,[(x-15,62),(x-13,72),(x,75),(x+13,72),(x+15,62),(x+9,65),(x-9,65)]); gp=P(p,[(x-4,42),(x+4,42),(x+4,66),(x-4,66)]); relief(p,gp,BR if s<0 else VI,4,.1,3,eng=(np.abs(((p.Y+(p.X-x))%7)-3.5)<1)*1.); relief(p,gd,BR if s<0 else VI,4,.2,3,amb=.08)
    for y0,up in((24,1),(203,0)):
        pl=P(p,[(38,y0+8),(46,y0),(210,y0),(218,y0+8),(218,y0+16),(206,y0+26),(50,y0+26),(38,y0+16)]); yy=p.Y-y0; en=((np.abs(yy-5)<.7)|(np.abs(yy-20)<.7)|((np.abs(((p.X+(yy-12)*np.where(((p.X//10)%2)==0,1,-1))%10)-5)<.8)&(yy>7)&(yy<18)&(X>24))).astype(np.float32); relief(p,pl,BR,6,.2,4+up,eng=en,o=4)
        for x in(50,206): put(p,disc(p,x,y0+12,5.4),INK); put(p,disc(p,x,y0+12,4),BR[5]); put(p,disc(p,x-1,y0+11,1.6),W)
    for y,fl in((27,-1),(226,1)):    # a horned skull over and under
        u=lambda Q:[(cx+a,y+(b if fl<0 else b)) for a,b in Q]; h=u([(-12,0),(-24,2),(-32,-10),(-30,-20),(-24,-8),(-12,-8)]); relief(p,P(p,h,s=True),BO,4,.1,3); relief(p,P(p,sy(h),s=True),BO,4,.1,4); sk=P(p,u([(0,-17),(13,-13),(16,0),(11,9),(8,20),(-8,20),(-11,9),(-16,0),(-13,-13)]),s=True); relief(p,sk,BO,8,.15,5,amb=.05)
        for s in(-1,1): e=P(p,u([(s*3,3),(s*11,-3),(s*11,3),(s*6,7)])); put(p,grow(e,1),INK); put(p,e,'ff8a3a' if s<0 else 'b08aff')
        put(p,P(p,u([(0,6),(2.4,11),(-2.4,11)])),INK); [put(p,(np.abs(p.X-cx-i*3.6)<.7)&(np.abs(p.Y-y-16)<3),INK) for i in(-1.5,-.5,.5,1.5)]
    return p
if __name__=='__main__': n,f={'1':('du_phong_1_ke_nuot_mat_troi',skull),'2':('du_phong_2_gio_chet',hour)}[sys.argv[2]]; a=np.clip(f().a,0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/{n}.png')
