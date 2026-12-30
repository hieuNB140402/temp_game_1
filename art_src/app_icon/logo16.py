"""Six more close pictures with the game's own fighters, each in colours of its own (five points a cell)."""
import sys
from logo15 import *
def skull(p,x,y,k,c,d,e,seed=0):
    """a gaunt dead face, turned a little, its jaw hanging"""
    g=np.random.default_rng(seed); t=g.uniform(-.8,.8); o=g.uniform(1.5,4.5); f=lambda Q:[(x+(a+t*.35*(b<2))*k,y+b*k) for a,b in Q]
    m=P(p,f([(-3.6,-3),(-3,-7),(-1,-8.6),(1.4,-8.4),(3.4,-6.4),(3.8,-3),(3.6,-.4),(2.4,1),(2.2,3.4),(-2,3.4),(-2.4,1),(-3.7,-.2)])); j=P(p,f([(-2.4,2+o),(-1.8,3+o),(1.8,3+o),(2.4,2+o),(1.9,6+o),(0,7+o),(-1.7,6+o)])); w=P(p,f([(-2.4,1),(2.4,1),(2.3,4+o),(-2.3,4+o)])); put(p,grow(m|j|w,1),e); put(p,w,e)
    for q in(m,j): put(p,q,d); put(p,q&(((p.X-x)*.5+(p.Y-y)*.25+D4*3)*(1 if x<34 else -1)*-1<.6),c)
    for s_ in(-1,1): put(p,P(p,f([(s_*.7+t*.4,-3.2),(s_*2.9+t*.4,-4),(s_*3.1+t*.4,-1.2),(s_*1.3+t*.4,-.4)])),e)
    put(p,P(p,f([(-.6+t*.6,1.4),(.6+t*.6,1.4),(t*.6,-.6)])),e); cr=np.abs(p.X-x-1.2*k-.8*np.sin(p.Y*1.3))<.5; put(p,cr&m&(p.Y<y-4*k),e)
# 7 the lantern shows who is walking with him
def lantern():
    p=Pic(256,256); lx,ly=39,79; D=np.hypot(p.X-lx,(p.Y-ly)*1.05); n=fbm(p.X,p.Y,5,16); grad(p,FULL,np.clip(1.-D/92+(n-.5)*.35,0,.99),('030409','06101e','0a2440','12507c','2a96c8','8ae0f8'),1.)
    g=np.random.default_rng(12)
    for i,(x,y,k) in enumerate(((92,22,1.),(74,16,1.15),(32,18,1.2),(9,26,1.3),(53,18,1.5),(94,54,1.5),(20,46,1.7),(8,72,1.8),(80,40,1.3))):
        l=float(np.clip(1.05-np.hypot(x-lx,y-ly)/88,0,1)); c=[('0a1c30','06101e'),('14466a','0a2440'),('3a94bc','14466a'),('a8e6f4','3a94bc')][int(min(3,l*4))]; skull(p,x,y,k,c[0],c[1],'04060c',i+3)
    s=cell('enemy_lantern_warlock__idle__0'); m=man(p,s,54,99,'8ae0f8','12507c',1.35,'5ac0e4'); p.glow((np.hypot(p.X-lx,p.Y-ly)<3)*1.,['c8f8ff','2a96c8'],(2,9),(.7,.6))
    gy=p.Y>97+(n-.5)*4; put(p,gy,'04060c'); put(p,gy&~shift(gy,0,1)&(D<62),'5ac0e4'); bits(p,40,('8ae0f8','2a96c8'),6); return p
# 8 seen from the bottom of the well
def well():
    p=Pic(256,256); cx,cy=51,47; D=np.hypot(p.X-cx,p.Y-cy); A=np.arctan2(p.Y-cy,p.X-cx); n=fbm(p.X,p.Y,5,14); m=D<51; grad(p,FULL,np.zeros((256,256)),('050806','050806'),1.)
    ring=[]; r0=50
    grad(p,m,np.clip(1.06-np.hypot(p.X-cx+4,p.Y-cy+6)/58+(n-.5)*.35,0,.99),('16402a','2c7a34','6ac03a','c0ec5a','f8ffc8'),1.)
    s=cell('enemy_welltaster__idle__0'); q,v=s; k,c=lay(s,55,122); put(p,k,'08100c'); lum=np.clip((c[...,1]-np.maximum(c[...,0],c[...,2])-.12)*5,0,1); put(p,k&(lum>.35),'8af04a'); put(p,k&(lum>.8),'f0ffb0'); d=k&(c.mean(-1)>.2)&(lum<=.35); put(p,d,'1e3424'); put(p,k&~shift(k,0,1),'c0ec5a')
    e=(lum>.5)&k; p.glow(e*1.,['8af04a','2c7a34'],(2,7),(.4,.3)); r0=46
    for i,(w,k_) in enumerate(((10,18),(14,20),(18,22))):
        ov=(D>=r0-.6)&((D<r0+w)|(i==2)); put(p,ov,'05080a'); t=((A/(2*np.pi)+.5)*k_+i*.5); f=t%1; j=np.floor(t).astype(int)%k_; q=np.random.default_rng(i+3).random(k_)[j]; b=(D>=r0+1+q*1.4)&(D<r0+w)&(f*r0*2*np.pi/k_>1.4); u=(D-r0)/w; v=np.clip(.9-i*.25-u*.4+(q-.5)*.24+(n-.5)*.4,0,.99); grad(p,b,v,('070c08','12201a','203a28','3c6a3a','7ab04a','d8f080'),1.); put(p,b&(D<r0+3),('e8ffa0','7ab04a','2c5030')[i]); r0+=w
    bits(p,40,('c0ec5a','8af04a','f8ffc8'),4,(20,10,84,80)); return p
# 9 bone, ink and one drop of red
def ink():
    p=Pic(256,256); n=fbm(p.X,p.Y,5,30); n2=fbm(p.X,p.Y,6,6); grad(p,FULL,np.clip(.9-np.hypot(p.X-50,p.Y-48)/150+(n-.5)*.4,0,.99),('a89a84','c8bca4','e0d6c0','f0e8d6'),1.)
    D=np.hypot(p.X-50,p.Y-40); R_=36+(n-.5)*5; w=(D<R_)&~((D>R_-7)&(n2>.6)); put(p,w,'c01c1c'); put(p,w&(n2>.62)&(D>18),'a01218'); put(p,w&(D<R_-4)&(np.hypot(p.X-40,p.Y-28)<16)&(D4<.35),'e03a2c')
    k,c=lay(cell('enemy_skullbeak__idle__0'),53,96); l=c.mean(-1); put(p,grow(k,1)&~k,'f0e8d6'); put(p,k,'0c0a0e'); put(p,k&(l>.15),'2a2630'); put(p,k&(l>.24),'5a5560'); 
    b=k&(c[...,0]>c[...,2]*1.15)&(l>.3); put(p,b,'c8bca4'); put(p,b&(l>.5),'fffaec'); r=k&(c[...,0]>.45)&(c[...,1]<.25); put(p,grow(r,1)&k&~b,'ff3a28'); put(p,r,'ff3a28')
    g=np.random.default_rng(8); gy=p.Y>95+(n2-.5)*7; put(p,gy,'0c0a0e')
    for x,h,a in((7,24,-.12),(17,15,.1),(90,20,.1),(99,28,-.05)): z=lambda Q:tr(Q,x,98,1.,a); put(p,P(p,z([(-1.4,2),(-1.4,-h),(1.4,-h),(1.4,2)]))|P(p,z([(-5,-h+3),(5,-h+3),(5,-h+5.4),(-5,-h+5.4)])),'0c0a0e')
    for _ in range(26): x,y=g.uniform(2,101),g.uniform(2,96); a=g.uniform(0,6); q=P(p,tr([(-2.6,0),(0,-.8),(2.6,0),(0,.8)],x,y,g.uniform(.4,1.),a)); put(p,q,'0c0a0e' if g.random()<.7 else 'a01218')
    return p
# 10 the reaper stoops over one man with one lit blade
def reaper():
    p=Pic(256,256); sky(p,40,74,('06040c','140c24','2c1848','5a2a78','a8489a'),92); n=fbm(p.X,p.Y,9,12); D=np.hypot(p.X-60,p.Y-46)
    m=D<43; grad(p,m,np.clip(.95-np.hypot(p.X-50,p.Y-26)/76+(n-.5)*.4,0,.99),('5a2a78','8a4aa0','c882c0','f0c0dc','fff0f4'),1.); put(p,np.abs(D-43)<.9,'fff0f4')
    z=cell('enemy_veyrath__atk_scythe_1__0.7'); k=man(p,(z[0],np.clip((z[1]*np.array([1.1,.95,1.35]))**1.35*2.3,0,1)),66,110,'e0a0ff','ffd0ec',1.); c=lay(z,66,110)[1]; sc=k&(c[...,0]>c[...,1]*1.6)&(c.mean(-1)>.16)&(p.Y<30)&(p.X<52); p.glow(sc*1.,['ff70b8','8a2a7a'],(2,8),(.5,.45))
    gy=p.Y>97+(n-.5)*5; put(p,gy,'08050e'); s=cell('hero_hellfire_samurai__idle__0.4'); s2=lay(s,20,99); p.glow(s2[0]*1.,['ff9a3a','a83a1a'],(3,10),(.45,.4)); man(p,s,20,99,'ffe0a0','ff8a3a',1.25,'fff4dc'); put(p,gy&~shift(gy,0,1),'a8489a'); bits(p,26,('ffb45a','ff7a2a'),4,(0,40,46,100)); bits(p,26,('e0a0ff','a8489a'),5); return p
# 11 the instant of the parry
def parry():
    p=Pic(256,256); cx,cy=57,44; dx,dy=p.X-cx,p.Y-cy; D=np.hypot(dx,dy); A=np.arctan2(dy,dx); g=np.random.default_rng(2); K=44; t=(A/(2*np.pi)+.5)*K; j=np.floor(t).astype(int)%K; f=np.abs((t%1)-.5)*2; q=g.random(K)[j]; s0=(8+34*g.random(K)**1.6)[j]
    grad(p,FULL,np.clip(1.-D/80,0,.99),('1a0c06','5a200a','c0560e','f8a820','ffe87a'),1.1); ray=(f<np.clip((D-s0)/46,0,1)*.95)&(q>.42); put(p,ray,'140a0c'); ray2=(f<np.clip((D-s0)/70,0,1)*.6)&(q<.22); put(p,ray2,'fffbe0')
    z=lambda Q:tr(Q,cx+1,cy+1,1.,.86)   # a sword as large as a man comes down out of the dark
    bl=P(p,z([(0,3),(-7,-7),(-9.5,-22),(-9.5,-90),(9.5,-90),(9.5,-22),(7,-7)])); U=(p.X-cx-1)*np.cos(.86)+(p.Y-cy-1)*np.sin(.86); V=-(p.X-cx-1)*np.sin(.86)+(p.Y-cy-1)*np.cos(.86)
    e=((np.abs(np.abs(U)-3.2)<.6)&(V<-14)).astype(np.float32); relief(p,bl,('0c080e','1c1620','342a38','564a5c','857688','b8a8b0','f0e4d8'),4,.16,7,eng=e,o=2); ru=bl&(np.abs(U)<1.6)&(V<-16)&(((V/5)%1)<.62)&(fbm(p.X,p.Y,3,3)>.4); p.glow(ru*1.,['ff5a2a','a81a1a'],(1.5,5),(.6,.4)); put(p,ru,'ff9a4a')
    man(p,cell('hero_hellfire_samurai__parry__0.3'),30,97,'fff0b0','ffd070',1.3,'fffbe0')
    a=np.abs(((A+.35)*8/(2*np.pi))%1-.5)*2; st=D<5+17*np.clip(a-.35,0,1)**2.2*2.2; p.glow((D<7)*1.,['ffffff','ffd070'],(3,10),(.9,.6)); put(p,grow(st,1),'ffd23a'); put(p,st,'ffffff'); put(p,np.abs(D-24)<.8,'fffbe0')
    for _ in range(26): b=g.uniform(0,6.3); r=g.uniform(16,44); x,y=cx+np.cos(b)*r,cy+np.sin(b)*r; put(p,P(p,tr([(-3,0),(0,-.8),(3,0),(0,.8)],x,y,g.uniform(.5,1.1),b)),'fffbe0' if g.random()<.6 else 'ffd23a')
    gy=p.Y>96; put(p,gy,'140a0c'); put(p,gy&(p.Y<97),'f8a820'); return p
# 12 the king who paid for the night, as a saint in gold leaf
def icon_king():
    p=Pic(256,256); cx,cy=52,33; n=fbm(p.X,p.Y,9,10); n2=fbm(p.X,p.Y,3,30); D=np.hypot(p.X-cx,p.Y-cy); A=np.arctan2(p.Y-cy,p.X-cx); G=('3a1c08','7a4410','b87a1c','e8b43a','ffe48a','fffbe0')
    grad(p,FULL,np.clip(.72-D/170+(n-.5)*.35+(n2-.5)*.4,0,.99),G[:5],1.); lf=((p.X.astype(int)%17)==0)|((p.Y.astype(int)%17)==0); put(p,lf&(n>.42),'7a4410'); ck=np.abs(n2-.5)<.012; put(p,ck,'3a1c08')
    ray=np.abs(((A*16/np.pi)%2)-1)<.5; put(p,(D>=31)&(D<37+7*(np.floor(A*16/np.pi)%2==0))&ray,'fffbe0'); put(p,D<31,'1a0a0a'); put(p,(np.abs(D-31)<1)|(np.abs(D-24)<.6),'ffe48a')
    for i in range(24): a=i*np.pi/12; q=np.hypot(p.X-cx-np.cos(a)*27.5,p.Y-cy-np.sin(a)*27.5); put(p,q<1.6,'c0281c' if i%2 else 'ffe48a')
    put(p,(D<23)&(np.abs(((A*20/np.pi)%2)-1)<.22)&(D>14),'7a2016')
    z=cell('enemy_auremont__idle__0'); man(p,(z[0],np.clip(z[1]**1.1*1.45,0,1)),53,134,'ffe48a','c0281c',1.,'1a0a0a')
    cr=P(p,[(43,24),(41,13),(45.5,18),(47.5,9),(50.5,17),(53,6),(55.5,17),(58.5,9),(60.5,18),(65,13),(63,24)]); 
    B=np.minimum(np.minimum(p.X,102-p.X),np.minimum(p.Y,102-p.Y)); put(p,B<5,'2a0c0a'); put(p,np.abs(B-5)<.6,'ffe48a'); put(p,np.abs(B-1.5)<.6,'b87a1c')
    for x in range(8,100,8):
        for a,b in((x,3),(x,99),(3,x),(99,x)): put(p,(np.abs(p.X-a)+np.abs(p.Y-b)<1.6),'c0281c')
    for s in(-1,1):   # wax runs: the gold weeps
        for x,l in(): X=cx+s*(x+26); put(p,(np.abs(p.X-X)<.8)&(p.Y>56)&(p.Y<56+l),'1a0a0a'); put(p,np.hypot(p.X-X,p.Y-56-l)<1.6,'1a0a0a')
    return p
R={'7':('07_anh_den_cua_nguoi_chet',lantern),'8':('08_day_gieng',well),'9':('09_muc_va_xuong',ink),'10':('10_tu_than_cui_xuong',reaper),'11':('11_khoanh_khac_do_don',parry),'12':('12_vi_vua_dat_vang',icon_king)}
if __name__=='__main__': n,f=R[sys.argv[2]]; a=np.clip(f().a[:N,:N],0,1); Image.fromarray((a*255).astype(np.uint8)).resize((515,515),0).crop((1,1,513,513)).save(f'{sys.argv[1]}/logo_{n}.png')
