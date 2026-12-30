"""Marks out of the game itself: its own fighters cell for cell on a ground of 128 cells, four points a cell (the game shows them at five)."""
import sys
_a=sys.argv[:]; sys.argv=['x','..','']
from shots5 import *
sys.argv=_a
SAM='hero_hellfire_samurai__'; VEY='enemy_veyrath__'; SYZ='enemy_syzareth__idle__0.4'
def two(p,cx=64,k=1.,mix=26):
    t=np.clip(.5+(p.X-cx)/(2*mix),0,1); n=fbm(p.X,p.Y,7,34); v=.45+.75*n; p.a+=((1-t)*v*k)[...,None]*c3('b8461c')*.85+(t*v*k)[...,None]*c3('4a2c9a')*.9
def dark(p,y,k=.75): p.a*=(1-k*np.clip((p.Y-y)/(p.h-y),0,1))[...,None]
def halo(p,m,cols=('ffd9a0','ff8a3a'),k=.5): p.glow((grow(m,1)&~m)*1.,cols,(1,4),(k,k*.6))
def sparks(p,x,y,n,sd,seed):
    g=np.random.default_rng(seed)
    for _ in range(n):
        a=g.uniform(0,6.28); r=6+abs(g.normal(0,sd)); X,Y=int(x+np.cos(a)*r),int(y+np.sin(a)*r)
        if 0<=X<p.w-1 and 0<=Y<p.h: p.a[Y,X:X+int(g.integers(1,3))]=c3('ffe6a8' if r<14 else('ff9a4a' if np.cos(a)<0 else 'b0a6ff'))*1.5
def arc(p,cx,cy,r,a0,a1,th,cols):
    D=np.hypot(p.X-cx,p.Y-cy); A=np.degrees(np.arctan2(p.Y-cy,p.X-cx)); t=((A-a0)%360)/((a1-a0)%360); h=th*np.clip(1-np.abs(t-.62)/.62,0,1)**.7*(t<=1); e=(r-D); m=(t<=1)&(e>0)&(e<h); p.glow(m*1.,cols[2:],(2,8),(.6,.45)); p.a[grow(m,1)&~m]*=.35; p.cover(m*1.,cols[2]); p.cover((m&(e<h*.55))*1.,cols[1]); p.cover((m&(e<h*.25))*1.,cols[0]); return m
FIRE=('fff6dc','ffc060','e8601e','8c1720')
def man(p,n,x,y,side=(.3,.3),col=('ffc070','a090ff'),own=1.1,hot=1.,out='050206',glow=None,k=.3):
    """a fighter as the game draws him: his own colours, a crisp dark line round him and light on his edges"""
    q=Pic(p.w,p.h,'000000'); m=fig(q,n,x,y,.1,side[0],side[1],col[0],col[1],own=own,hot=hot)
    if glow: p.glow(m*1.,glow,(3,9),(k,k))
    p.a[grow(m,1,True)]=c3(out); p.a[m]=q.a[m]; return m
def eyes(p,P,c):
    for x,y in P: z=((np.abs(p.X-x-.5)<1.1)&(np.abs(p.Y-y-.5)<.6))*1.; p.glow(z,[c,c],(1,4),(.7,.35)); p.cover(z,'fff4ff')
def ground(p,y,c0,c1): f=p.Y>=y; p.a[f]*=.35; p.add(f*np.exp(-(p.Y-y)/7)*np.exp(-((p.X-60)/50)**2),c0,.45); p.add((np.abs(p.Y-y-.5)<.6)*np.exp(-((p.X-60)/60)**2),c1,.5)
def vig(p,k=.55): p.a*=(1-k*np.clip(np.hypot(p.X-64,p.Y-64)/90,0,1)**2.2)[...,None]
def parry():
    p=Pic(128,128,'000000'); two(p,60,.62); ring(p,70,44,41,-2.2,w=.9,k=1.3,rays=1.3,spread=1.5); vig(p); ground(p,119,'ff9a4a','ffc080')
    man(p,VEY+'atk_scythe_1__0.7',90,122,(.5,.35),('ffb060','a090ff'),1.45,glow=('7a5ae0','3a2488'),k=.45); man(p,SAM+'parry__0.3',33,125,(.1,.45),('ff9a50','ffd890'),1.12,glow=('e0561e','8c1720'),k=.35); x,y=60,69
    for R,k in((10,1.),): p.add((np.abs(np.hypot(p.X-x,p.Y-y)-R)<.7)*1.,'ffc060',k)
    flare(p,x,y,40,k=1.); sparks(p,x,y,46,12,3); return p
def titan():
    p=Pic(128,128,'000000'); n=fbm(p.X,p.Y,3,30); D=np.hypot(p.X-62,p.Y-38); p.add(np.exp(-(D/58)**2)*(.35+n),'9a2c14',1.05); p.add((.3+n*.6)*np.clip(p.Y/128,0,1),'241650',.8); vig(p,.6); man(p,SYZ,62,130,(.15,.15),('ff8a3a','ff8a3a'),1.3,1.,glow=('e0561e','8c1720'),k=.45); dark(p,62,.93); ground(p,121,'ff9a4a','ffc080')
    man(p,SAM+'skill_pyre__0.15',62,127,(.35,.35),('ffc070','ffb060'),1.12,1.2,glow=('ff9a4a','8c1720'),k=.55); return p
def versus():
    p=Pic(128,128,'000000'); n=fbm(p.X,p.Y,5,24); k=(p.Y-120)+p.X*.92; side=k>0
    a=Pic(128,128,'000000'); a.add(.25+n*.75,'33207a',.95); a.add(np.exp(-(np.hypot(p.X-50,p.Y-34)/40)**2),'5a40c0',.4); ring(a,86,30,30,2.6,w=.9,k=.8); man(a,'enemy_malvok__idle__0.4',70,106,(.3,.35),('ffb060','a090ff'),1.5,1.1,glow=('6a50d0','3a2488'),k=.4); vig(a,.4)
    b=Pic(128,128,'000000'); b.add(.25+n*.8,'9a3414',1.05); b.add(np.exp(-(np.hypot(p.X-86,p.Y-96)/42)**2),'e0702a',.4); man(b,'hero_valeria_veyr__idle__0.4',84,126,(.3,.2),('ffc070','ffb060'),1.1,glow=('ff9a4a','8c1720'),k=.4); vig(b,.4)
    p.a=np.where(side[...,None],b.a,a.a); d=np.abs(k)/1.36; w=1.9*np.clip(1-np.abs(p.X-64)/82,0,1); p.a[d<w+1.6]=c3('050206'); p.add(np.exp(-(d/4)**2),'ffb060',.35); p.cover((d<w)*1.,'fff6dc'); sparks(p,64,60,34,20,5); return p
def fall():
    p=Pic(128,128,'000000'); two(p,50,.62); ring(p,40,38,33,-2.4,w=.9,k=1.3,rays=1.3,spread=1.5); vig(p); man(p,'enemy_vaelor__idle__0.4',92,142,(.35,.35),('ffb060','a090ff'),1.55,1.1,glow=('6a50d0','3a2488'),k=.45)
    m=man(p,SAM+'counter_air__0.4',40,72,(.3,.3),('ffc070','ffd890'),1.12,1.15,glow=('ff9a4a','8c1720'),k=.45); eyes(p,[],'ff4a3a'); D=np.hypot(p.X-20,p.Y-26); A=np.degrees(np.arctan2(p.Y-26,p.X-20)); t=(A+34)/134; h=11*np.clip(np.sin(np.clip(t,0,1)*np.pi),0,1)**.8*((t>0)&(t<1)); e=61-D; a=(e>0)&(e<h)&~m; p.glow(a*1.,('e8601e','8c1720'),(2,7),(.6,.4))
    for lo,c in((9,'e8601e'),(.6,'ffc060'),(.3,'fff6dc')): p.cover((a&(e<h*min(lo,1)))*1.,c)
    sparks(p,70,62,30,10,6); return p
def four():
    p=Pic(128,128,'000000'); two(p,64,.62,40); b=ring(p,64,48,45,-1.0,w=1.,k=1.35,rays=1.4,spread=1.6); vig(p); ground(p,121,'ff9a4a','ffc080')
    for n,x,y,c,g in(('hero_althea_cineris__idle__0.15',97,99,('a090ff','c0b0ff'),'6a50d0'),('hero_aldric_veyr__skill_bulwark__0.6',36,104,('ffb060','8f86ff'),'c0602a'),('hero_valeria_veyr__idle__0.4',90,126,('ff9a50','b0a6ff'),'6a50d0'),(SAM+'skill_pyre__0.15',44,126,('ffc070','ffb060'),'e0561e')): man(p,n,x,y,(.25,.25),c,1.12,1.1,glow=(g,g),k=.22)
    flare(p,*b,46,k=.8); return p
R={'1':('1_do_don',parry),'2':('2_doi_dau_trum_cuoi',titan),'3':('3_chia_doi',versus),'4':('4_chem_tu_tren_khong',fall),'5':('5_bon_anh_hung',four)}
if __name__=='__main__': n,f=R[sys.argv[2]]; pixels(f(),4,72,dith=.03).save(f'{sys.argv[1]}/logo_{n}.png')
