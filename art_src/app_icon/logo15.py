"""Six close pictures with the game's own fighters, five points a cell as in the game (103 cells a side, drawn on a corner of the usual 256)."""
import sys
from logo14 import *
N=103
def cell(n,flip=False):
    c=np.array(Image.open(HERE+'/cells/'+n+'.png').convert('RGBA')); l,k=nd.label(c[...,3]>0,np.ones((3,3))); z=nd.sum(c[...,3]>0,l,range(1,k+1)); q=np.isin(l,1+np.where(z>12)[0]); ys,xs=np.where(q); q=q[ys.min():ys.max()+1,xs.min():xs.max()+1]; v=c[ys.min():ys.max()+1,xs.min():xs.max()+1,:3].astype(np.float32)/255
    return (q[:,::-1],v[:,::-1]) if flip else (q,v)
def lay(s,x,feet):
    """mask and colours of a figure on the canvas; x is its middle, feet the row under it"""
    q,v=s; h,w=q.shape; X,Y=int(x-w//2),int(feet-h); m=place(256,256,q,X,Y); c=np.zeros((256,256,3),np.float32); a,b=max(Y,0),max(X,0); c[a:Y+h,b:X+w]=v[a-Y:,b-X:]; return m,c
def man(p,s,x,feet,lc='ffb45a',rc='a48cf0',lum=1.1,line=None,out=1,g=1.0):
    m,c=lay(s,x,feet)
    if line: put(p,grow(m,out+2)&~grow(m,out),line)
    put(p,grow(m,out)&~m,INK); p.a[m]=np.clip(c[m]**g*lum,0,1); put(p,m&~shift(m,1,0),lc) if lc else None; put(p,m&~shift(m,-1,0),rc) if rc else None; return m
def ghost(p,s,x,feet,body,edge,eye=None,ey=0):
    m,_=lay(s,x,feet); put(p,grow(m,1)&~m,INK); put(p,m,body); put(p,m&~shift(m,1,1),edge); return m
def sky(p,cx,cy,cols,r=95,seed=6,k=.6): n=fbm(p.X,p.Y,seed,26); grad(p,FULL,np.clip(1.05-np.hypot(p.X-cx,p.Y-cy)/r+(n-.5)*k,0,.99),cols,1.)
def halves(p,cx,cy,a,b,r=95,seed=6):
    n=fbm(p.X,p.Y,seed,26); t=np.clip(1.05-np.hypot(p.X-cx,p.Y-cy)/r+(n-.5)*.6,0,.99); L=p.X+(n-.5)*26+D4*14<cx; grad(p,L,t,a,1.); grad(p,~L,t,b,1.)
def flames(p,y,h,cols,seed=3,amp=1.):
    n=fbm(p.X,p.Y*.45,seed,9); m2=fbm(p.X,p.Y,seed+1,26); t=(p.Y-(y-h*(m2*1.5-.2)*amp))/h+(n-.5)*1.3
    for z,c in zip((0,.3,.62,.95),cols): put(p,t>z,c)
def bits(p,n,cols,seed,box=(0,0,N,N)):
    g=np.random.default_rng(seed)
    for _ in range(n): x,y=int(g.uniform(box[0],box[2])),int(g.uniform(box[1],box[3])); p.a[y,x:x+int(g.integers(1,3))]=c3(cols[int(g.integers(len(cols)))])
WA=('0c060a','2a0e10','6a2016','b84a1c','f0923a'); VO=('08060e','1a1030','3a2468','6a4cb0','a48cf0')
ALD='hero_aldric_veyr__'; 
# 1 Aldric lifts the sword and his dead stand up with him
def legion():
    p=Pic(256,256); halves(p,52,40,WA,VO); D=np.hypot(p.X-52,p.Y-42); n=fbm(p.X,p.Y,9,12); L=p.X<52
    q=Pic(256,256); sun(p,52,42,31,('8c2412','d04e18','f4882e','ffe0a0'),5,.62,N=60); sun(q,52,42,31,('3a2a7a','6a54c8','a48cf0','ece2ff'),5,.62,N=60); p.a[~L&(D<56)&(np.abs(q.a-0).sum(-1)>=0)&(D>=31)]=np.where(np.isin(np.round(q.a.sum(-1),3),np.round(c3('030306').sum(),3))[...,None],p.a,q.a)[~L&(D<56)&(D>=31)]
    s=cell(ALD+'idle__0.4'); f=cell(ALD+'idle__0.4',True)
    for x,y,b,e,k in((8,86,'2a1a4a','6a4cb0',f),(96,86,'2a1a4a','8a6cd0',s),(24,92,'1e1238','8a5ad0',f),(80,92,'1e1238','a48cf0',s)):
        m=ghost(p,k,x,y,b,e); hx=x+(2 if k is s else -2); g=(np.abs(p.X-hx)<3)&(np.abs(p.Y-(y-50))<.8)&m; put(p,g,'e8dcff')
    man(p,cell(ALD+'skill_bulwark__0.6'),50,101,'ffc070','b8a0ff',1.15,'fff4dc'); gy=p.Y>97+np.sin(p.X*.5)*1.2+(n-.5)*5; put(p,gy,'0c0814'); put(p,gy&~shift(gy,0,1),'b8783c'); bits(p,50,('a48cf0','6a4cb0','ffc070'),4); return p
# 2 the Samurai comes down out of the black sun
def descent():
    p=Pic(256,256); sky(p,54,44,('0c0408','2c080c','6a1410','b02c14','e8641e'),92); D=sun(p,56,40,33,('8c1a10','d8421a','ff8a34','ffe2a0'),8,.75,N=64); n=fbm(p.X,p.Y,9,12); put(p,(D<31)&(np.abs(n-.5)<.02),'5a1210')
    d=np.hypot(p.X-34,p.Y-38); a=np.degrees(np.arctan2(p.Y-38,p.X-34)); t=(a+62)/176; h=13*np.clip(np.sin(np.clip(t,0,1)*np.pi),0,1)**.7*((t>0)&(t<1)); e=57-d; m=(e>0)&(e<h); put(p,grow(m,1)&~m,INK)
    for lo,c in((9,'c8301a'),(.72,'ff7a2a'),(.45,'ffc860'),(.2,'fffbe8')): put(p,m&(e<h*lo),c)
    flames(p,96,20,('5a0e0c','b02c14','ff7a2a','ffd070'),5)
    for x,y,a_,k in((12,103,-1.35,1.),(30,106,-1.75,.8),(72,107,-1.4,.85),(92,103,-1.8,1.05)):   # hands of the pit
        f=lambda Q:tr(Q,x,y,k,a_+np.pi/2); h_=P(p,f([(-3,4),(-3.4,-12),(-6,-17),(-4.6,-18),(-2.4,-14),(-3,-24),(-1.6,-24),(-.8,-15),(0,-26),(1.4,-26),(1.2,-15),(2.8,-23),(4,-22.4),(3.2,-12),(6.4,-15),(6.8,-13.6),(3.4,-7),(3,4)])); put(p,grow(h_,1)&~h_,'ff7a2a'); put(p,h_,'14060a')
    man(p,cell('hero_hellfire_samurai__counter_air__0.4'),46,72,'ffd890','ff9a4a',1.15,'fff4dc'); bits(p,60,('ffd070','ff7a2a','b02c14'),6); return p
# 3 Valeria has cut the blood moon in two
def shadow():
    p=Pic(256,256); n=fbm(p.X,p.Y,6,30); grad(p,FULL,np.clip(.95-np.hypot(p.X-52,p.Y-40)/105+(n-.5)*.3,0,.99),('08040a','14060e','260a14','420e1a'),1.)
    ux,uy=.66,-.75; nx,ny=-uy,ux; d=(p.X-54)*nx+(p.Y-36)*ny+(fbm(p.X,p.Y,2,7)-.5)*2; k=fbm(p.X,p.Y,8,13)
    for side,ox,oy in((1,6,3),(-1,-5,1)):
        cx,cy=52+ox,42+oy; D=np.hypot(p.X-cx,p.Y-cy); h=(d*side>3.4); m=(D<40)&h; e=(D<48)&(D>=40)&h; put(p,e&(D4<np.clip((48-D)/8,0,1)*.7),'7a1420')
        grad(p,m,np.clip(.98-np.hypot(p.X-cx+14,p.Y-cy+16)/72+(k-.5)*.28,0,.99),('6a1018','a8202a','dc4038','f8845c','ffd0a0'),1.); put(p,h&(np.abs(D-40)<1),'ffd8b0')
        for x,y,q in((-16,-18,6),(20,14,6),(4,-28,3.5),(-26,6,3.5),(24,-14,4)): Q=np.hypot(p.X-cx-x,p.Y-cy-y); put(p,(Q<q)&m&(p.X-cx-x+p.Y-cy-y<0),'a8202a'); put(p,(np.abs(Q-q)<.7)&m&(p.X-cx-x+p.Y-cy-y>1),'ffd0a0')
        put(p,m&(d*side<5.4),'fff4dc')
    g=np.random.default_rng(3)
    for _ in range(22):   # splinters of the moon along the cut
        t=g.uniform(-40,46); o=g.normal(0,3); x,y=54+ux*t+nx*o,36+uy*t+ny*o; w=g.uniform(1,2.4); q=P(p,tr([(-w,0),(0,-w*1.5),(w,.3),(0,w)],x,y,1.,g.uniform(0,6))); put(p,q,('ffd0a0','f8845c','dc4038')[int(g.integers(3))])
    man(p,cell('hero_valeria_veyr__idle__0.4'),50,99,'ffd0a0','ff6a5a',1.2,'ffe8d0'); gy=p.Y>97+np.sin(p.X*.45)*1.1; put(p,gy,'0a0408'); put(p,gy&~shift(gy,0,1),'dc4038'); return p
# 4 Althea over still water, under a moon with its light put out
def moonless():
    p=Pic(256,256); hz=80; sky(p,54,38,('05060e','0c1024','1c2450','3c4a90','8a9ae0'),84); D=sun(p,54,38,32,('24306a','5a6cc0','a8b8f0','ffffff'),5,.42,N=70); n=fbm(p.X,p.Y,9,12); put(p,(D<30)&(np.abs(n-.5)<.018),'1c2450')
    g=np.random.default_rng(4)
    for i in range(9):
        a=i*2*np.pi/9+.3; x,y=54+np.cos(a)*42,40+np.sin(a)*36; q=P(p,tr([(0,-6),(2.4,0),(0,6),(-2.4,0)],x,y,1.,a)); put(p,grow(q,1),INK); put(p,q,'8a9ae0'); put(p,q&~shift(q,1,1),'ffffff'); 
    F=p.Y>=hz; s=cell('hero_althea_cineris__idle__0.15'); q=Pic(256,256); q.a=p.a.copy(); man(q,s,54,82,'e8ecff','c8a0ff',1.25,'e8ecff')
    for y in range(hz,N+2):
        sy_=int(hz-(y-hz)*1.5-1); o=int(round(1.6*np.sin(y*.9)+1.*np.sin(y*.37)))
        if sy_>=0: p.a[y]=np.roll(q.a[sy_],o,0)*np.array([.42,.46,.72])
        if y%4==0: p.a[y]=p.a[y]*.6+c3('5a6cc0')*.22
    put(p,(np.abs(p.Y-hz)<.6)&(np.abs(p.X-54)<46),'c8d0ff'); man(p,s,54,78,'e8ecff','c8a0ff',1.25,'f4f6ff')
    for r in(10,18,27): e=np.abs(np.hypot((p.X-54)/1.,(p.Y-hz-4)*3.4)-r)<1.1; put(p,e&F,'a8b8f0')
    bits(p,46,('a8b8f0','ffffff','8a5ad0'),5); return p
# 5 Azkarn waits; every sword in the ground is someone who came before
def keeper():
    p=Pic(256,256); sky(p,51,36,('08060c','1c0c10','44140e','8a2c10','d0601c'),88); D=np.hypot(p.X-50,p.Y-42)
    for r,c in((54,'8a2c10'),(49,'44140e')): put(p,np.abs(D-r)<.8,c)
    for i in range(24): a=i*np.pi/12; l=7 if i%6==0 else 3.5; w=1.3 if i%6==0 else .6; q=P(p,[(50+np.cos(a)*54+np.sin(a)*w,42+np.sin(a)*54-np.cos(a)*w),(50+np.cos(a)*(54-l),42+np.sin(a)*(54-l)),(50+np.cos(a)*54-np.sin(a)*w,42+np.sin(a)*54+np.cos(a)*w)]); put(p,q,'d0601c')
    s=cell('enemy_azkarn__idle__0'); m,_=lay(s,54,119); p.glow(m*1.,['e8641e','8a2c10'],(3,9),(.35,.3)); man(p,s,54,119,'ffb45a','ff7a2a',1.35,None,1,.9); n=fbm(p.X,p.Y,9,12)
    for x,l,a,c in((6,30,-.16,0),(20,22,.14,1),(33,15,-.1,0),(84,17,.1,1),(97,28,-.12,0),(70,12,.22,0)):
        z=lambda Q:tr(Q,x,104,1.,a); b=P(p,z([(-2.2,0),(-2.2,-l),(2.2,-l),(2.2,0)])); h=P(p,z([(-6.5,-l-2.4),(6.5,-l-2.4),(6.5,-l+.6),(-6.5,-l+.6)]))|P(p,z([(-1.2,-l-10),(1.2,-l-10),(1.2,-l),(-1.2,-l)]))|disc(p,*z([(0,-l-11)])[0],2); m=b|h; put(p,grow(m,1),INK); put(p,m,'2a1a20'); put(p,b,'4a4a5c'); put(p,m&~shift(m,1,1),'ffb45a'); put(p,b&~shift(b,-1,0),'7a8098')
    gy=p.Y>97+np.sin(p.X*.4)*1.3+(n-.5)*6; put(p,gy,'0c0608'); put(p,gy&~shift(gy,0,1),'e8641e'); bits(p,60,('ffb45a','e8641e','8a2c10'),7); return p
# 6 the one who stood at his left hand
def comrade():
    p=Pic(256,256); halves(p,46,52,WA,VO,100); n=fbm(p.X,p.Y,9,12); q,v=cell('enemy_eclipsed_knight__idle__0'); s=cell(ALD+'idle__0.4')
    i=Image.fromarray((np.clip((v.mean(-1,keepdims=True)*c3('8c86b4')*1.5+np.clip(v[...,:1]-v[...,2:]*1.25-.1,0,1)*c3('ff6a2a')*3.2)**1.25*1.25,0,1)*255).astype(np.uint8)).quantize(14,dither=0).convert('RGB'); e=(q,np.array(i).astype(np.float32)/255); X=75; F=q.shape[0]+3
    m,_=lay(e,X,F); p.glow(m*1.,['8a6cd0','3a2468'],(2,8),(.5,.4)); man(p,e,X,F,'cdbcff','a48cf0',1.); 
    k=p.X-44+(p.Y-52)*.2; w=2.2*np.clip(1-np.abs(p.Y-50)/62,0,1)**.5; c=np.abs(k)<w; p.glow(c*1.,['ffd890','f0923a'],(2,7),(.5,.35)); put(p,np.abs(k)<w+1,'ffc070'); put(p,c,'fffbea')
    man(p,s,24,99,'ffc070','fff0c8',1.25,'fff4dc'); gy=p.Y>97+(n-.5)*4; put(p,gy&(p.X<44),'1a0a0a'); put(p,gy&(p.X>=44),'0e0a1c'); put(p,gy&~shift(gy,0,1)&(p.X<44),'f0923a'); put(p,gy&~shift(gy,0,1)&(p.X>=44),'a48cf0'); bits(p,30,('ffc070','f0923a'),3,(0,0,40,N)); return p
R={'1':('1_dao_quan_dung_day',legion),'2':('2_roi_tu_mat_troi_den',descent),'3':('3_valeria_chem_doi_trang',shadow),'4':('4_althea_tren_mat_nuoc',moonless),'5':('5_ke_giu_gio_chet',keeper),'6':('6_nguoi_dong_doi_cu',comrade)}
if __name__=='__main__': n,f=R[sys.argv[2]]; a=np.clip(f().a[:N,:N],0,1); Image.fromarray((a*255).astype(np.uint8)).resize((515,515),0).crop((1,1,513,513)).save(f'{sys.argv[1]}/logo_{n}.png')
