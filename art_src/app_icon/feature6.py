import sys
from shots5 import *
from logos5 import chained
def ti(O,s,px,x,y,anchor='m',col=None): t=P2.title(s,px,2,col or P2.IVO5,wid=5); paste(O,t,x-(t.width/2 if anchor=='m' else t.width if anchor=='r' else 0),y)
def a():   # the blow about to fall, lit by the spark alone
    p=Pic(256,125,'000000'); im=np.array(Image.open(f'{ROOT}/assets/sprites/backgrounds/bg_ch5.png').convert('RGB'),np.float32)/255; g=im[122:247,7:263]**1.45; cx,cy=108,73; D=np.hypot(p.X-cx,(p.Y-cy)*1.1); l=.05+.6*np.exp(-(D/44)**2)+.12*np.exp(-(D/90)**2); t=np.clip((p.X-90)/110,0,1)[...,None]; p.a+=g*l[...,None]*(np.array([1.2,.8,.7])*(1-t)+np.array([.75,.7,1.3])*t)*1.4; p.add(np.exp(-(np.hypot(p.X-190,p.Y-52)/62)**2),'3c2470',.75); p.add(np.exp(-(D/62)**2),'8a3014',.35)
    m=fig(p,'enemy_veyrath__atk_scythe_1__0.7',186,122,.05,1.,.45,'ffa050','7a6ae0',hot=1.); fig(p,'hero_hellfire_samurai__parry__0.3',68,121,.10,.3,1.,'b03a2a','ffd890',own=.22)
    for x,y in((171,41),(179,40)): z=((np.abs(p.X-x)<2)&(np.abs(p.Y-y)<1.2))*1.; p.glow(z,['c070ff','6a2ac0'],(1,4),(.5,.2)); p.add(z,'ffffff',2)
    for R,k in((34,.35),(23,.7),(13,1.2)): p.add((np.abs(np.hypot(p.X-cx,p.Y-cy)-R)<.75)*1.,'ffc060',k)
    flare(p,cx,cy,120,k=1.); q=np.random.default_rng(3)
    for _ in range(70):
        u=q.uniform(0,6.28); r_=abs(q.normal(0,34))+6; x,y=int(cx+np.cos(u)*r_*1.3),int(cy+np.sin(u)*r_)
        if 1<x<254 and 1<y<123: p.a[y,x:x+int(q.integers(1,3))]=c3(['ffe0a0','ffb060','e0561e'][int(q.integers(3))])*1.2
    O=pixels(p,4,56); ti(O,'Sunless Duel',46,14,12,'l'); return O
def b():   # the sun nobody may let go
    p=Pic(512,256); p.ox=236; p.X=p.X-236; chained(p); hz=226; F=p.Y>=hz; n=fbm(p.X,p.Y,8,24); p.a[F]*=.0; p.add(F*np.exp(-((p.X-128)/120)**2)*np.exp(-(p.Y-hz)/14)*(.4+n),'e0702a',.7); p.add((np.abs(p.Y-hz)<.7)*np.exp(-((p.X-128)/170)**2),'ffc080',.9)
    for q in range(5): pass
    p.X=p.X+236; fig(p,'hero_aldric_veyr__idle__0.4',232,228,.03,.15,1.,'5a50a0','ffb060'); p.a=p.a[:250]; O=pixels(p,2,48); ti(O,'Sunless',68,226,76); ti(O,'Duel',96,226,216,col=FIR); return O
def c():   # what the water shows
    p=Pic(512,250,'000000'); hz=118; sky(p,256,90,230,'2a1a4a',1.1); bb=ring(p,256,66,52,-.8,w=1.1,k=1.5,rays=1.3,spread=1.5); F=p.Y>=hz; p.a[F]=0; n=fbm(p.X,p.Y,6,40); p.add(F*np.exp(-((p.X-256)/150)**2)*np.exp(-((p.Y-178)/70)**2)*(.35+n*.9),'a01c26',1.15); rp=lambda i:round((1.4*np.sin(i*.8)+1.1*np.sin(i*.33))*min(1,(i-hz)/40)) if i>hz else 0
    fig(p,'enemy_syzareth__idle__0.4',256,hz+1,.2,.9,.9,'ff5a48','ff5a48',hot=1.4,down=True,rip=rp,own=.6); p.a[F&(p.Y.astype(int)%6==0)]*=.72; p.add(np.exp(-((p.Y-hz)/.8)**2)*np.exp(-((p.X-256)/210)**2),'ffd0a0',1.); q=np.random.default_rng(4)
    for _ in range(70): x,y=int(q.normal(256,110)),int(q.uniform(hz+4,246)); p.a[y,max(x,0):max(x,0)+int(q.integers(4,16))]+=c3('ff7a5a')*.3
    fig(p,'hero_hellfire_samurai__idle__0.4',256,hz+1,.05,1.,.9); flare(p,*bb,130); O=pixels(p,2,52); ti(O,'Sunless',60,200,104); ti(O,'Duel',60,812,104,col=COL); return O
for k in sys.argv[2]: o={'a':a,'b':b,'c':c}[k]().convert('RGB'); o.save(f'{OUT}/feature/feature_{k}.png'); print(k,o.size)
