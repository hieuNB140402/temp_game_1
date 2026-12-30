"""The fourth set: the dark, one light, a few words. Figures stand at 3 or 4 points a pixel, never larger than in the game (5)."""
import sys,os
from dark import *
from logos4 import rim,smooth,hoodshape
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]
def words(p,s,px,x,y,col='f0e2c8',glow='ff8a3a',k=1.,anchor='m',track=0,g=.35):
    f=font(int(px*Q*2),700); wd=sum(f.getlength(c)+track*Q*2 for c in s)-track*Q*2; im=Image.new('L',(p.w*Q*2,int(px*1.7)*Q*2)); d=ImageDraw.Draw(im); u=x*Q*2-(wd/2 if anchor=='m' else wd if anchor=='r' else 0)
    for c in s: d.text((u,0),c,font=f,fill=255); u+=f.getlength(c)+track*Q*2
    a=np.array(im.resize((p.w*Q,im.height//2),Image.BOX),np.float32)/255; m=np.zeros(p.X.shape,np.float32); y0=int(y*Q); h=min(a.shape[0],m.shape[0]-y0); m[y0:y0+h]=a[:h]
    p.glow(m,[glow,glow,glow],(4,16,50),(g,g*.7,g*.5)); p.a=p.a*(1-m[...,None])+m[...,None]*c3(col)*1.15*k; return wd/Q/2
def mask(p,n,k,cx,feet,flip=False,down=False):
    """a figure's shape, its pixels k points large"""
    s=np.array(Image.open(f'{HERE}/cells/{n}.png').convert('RGBA'))[...,3]>0; l,q=nd.label(s,np.ones((3,3))); z=nd.sum(s,l,range(1,q+1)); s=np.isin(l,1+np.where(z>25)[0])
    h,q=nd.label(~s); z=nd.sum(~s,h,range(1,q+1)); s|=np.isin(h,1+np.where(z<14)[0])
    if flip: s=s[:,::-1]
    if down: s=s[::-1]
    s=np.repeat(np.repeat(s,k*Q,0),k*Q,1).astype(np.float32); m=np.zeros(p.X.shape,np.float32); x=int(cx*Q-s.shape[1]//2); y=int(feet*Q) if down else int(feet*Q-s.shape[0]); x0,y0=max(x,0),max(y,0); x1,y1=min(x+s.shape[1],m.shape[1]),min(y+s.shape[0],m.shape[0]); m[y0:y1,x0:x1]=s[y0-y:y1-y,x0-x:x1-x]; return np.clip((nd.gaussian_filter(m,k*Q*.62)-.46)*7+.5,0,1)   # a smooth shape, no steps of pixels
def fog(p,cx,cy,r,col,k=1.,seed=4,s=160,sq=1.): p.add(np.exp(-(np.hypot(p.X-cx,(p.Y-cy)*sq)/r)**2)*(.25+fbm(p.X,p.Y,seed,s)),col,k)
DEM=[(-106,0),(-96,-32),(-60,-56),(-34,-68),(-30,-96),(-42,-112),(-60,-128),(-74,-158),(-70,-192),(-54,-158),(-30,-140),(-16,-148),(0,-152)]
def mirror(p,cx,hz,k,sig=1.4,eyes=1.):
    """what looks up out of the water: smooth, drawn, horned"""
    q=[(cx+x*k,hz-y*k) for x,y in DEM]; q+=[(2*cx-x,y) for x,y in q[-2::-1]]; m=p.poly(q); rp=(2.6*np.sin(p.Y*.19/k**.4+np.sin(p.X*.03)*1.5)*np.clip((p.Y-hz)/(110*k),.03,1)+1.1*np.sin(p.Y*.43))*k**.5; m=nd.map_coordinates(m,[p.Y*Q,(p.X+rp)*Q],order=1); on=p.Y>=hz
    fog(p,cx,hz+88*k,150*k,'a01c26',.95,7,90*k); p.a*=np.where(on,1.,1.)[...,None]; p.cover(m*on,'050206',.97); e=nd.gaussian_gradient_magnitude(m,sig*Q); p.add(e/e.max()*on,'ff5a48',.55)
    for sx in(-1,1): z=p.poly([(cx+sx*8*k,hz+116*k),(cx+sx*27*k,hz+109*k),(cx+sx*24*k,hz+118*k),(cx+sx*12*k,hz+122*k)],soft=.8*k); p.glow(z,['ff7a5a','d0342e','8c1720'],(3*k,8*k,20*k),(.7*eyes,.5*eyes,.3*eyes)); p.add(z,'fff0d8',1.6*eyes)
def water(p,hz,cx,w): p.a*=np.where(p.Y>=hz,.12,1.)[...,None]; return lambda:p.add(np.exp(-((p.Y-hz)/1.3)**2)*np.exp(-((p.X-cx)/w)**2),'ffd0a0',.95)
def feat():
    p=Pic(1024,500); hz=306; fog(p,512,190,420,'2a1f4a',.9); fog(p,250,250,330,'3a1218',.7,9); b=ring(p,512,196,160,-.75,w=1.6,k=1.1); ln=water(p,hz,512,360); mirror(p,512,hz,1.0); ln(); m=mask(p,'hero_hellfire_samurai__counter_air__0.4',2,512,hz+1) if False else mask(p,'hero_aldric_veyr__idle__0.4',2,512,hz+1); p.cover(m,'030205'); rim(p,m,w=1.1,k=1.); flare(p,*b,300)
    words(p,'Blade',118,322,142,anchor='r',track=3); words(p,'Pulse',118,702,142,anchor='l',glow='8f86ff',col='e6e2f4',track=3); return p
def s1():
    p=Pic(1080,1920); hz=1010; fog(p,540,640,640,'2a1f4a',1.); b=ring(p,540,640,320,-.75,w=2.2,k=1.1); ln=water(p,hz,540,420); mirror(p,540,hz,2.5,2.4); ln(); m=mask(p,'hero_hellfire_samurai__idle__0.4',4,540,hz+2); p.cover(m,'030205'); rim(p,m,w=1.6,k=1.05); flare(p,*b,560); words(p,'Who is',128,540,1590); words(p,'looking back?',128,540,1716,glow='d0342e'); return p
def s2():
    p=Pic(1080,1920); fog(p,330,1180,520,'2a1430',.9); fog(p,820,560,520,'1c1a44',.8,9); cx,cy,r=250,1500,1020; D=np.hypot(p.X-cx,p.Y-cy); A=np.arctan2(p.Y-cy,p.X-cx); t=np.clip((A+1.62)/1.12,0,1); on=(A>-1.62)&(A<-.5); w=2+46*np.clip(np.sin(np.pi*t**.8),0,1)**1.4; d=r-D; bl=np.exp(-np.maximum(d,0)/w)*(d>=0)*on*np.clip(np.sin(np.pi*t),0,1)**.6; p.add(bl,'6a5ce0',.7); p.add(np.exp(-(d/2.4)**2)*on*np.clip(np.sin(np.pi*t),0,1)**.5,'f4f0ff',2.); p.add(np.exp(-np.abs(d)/12)*(d<0)*on*np.clip(np.sin(np.pi*t),0,1),'8f86ff',.35)
    for sx,sy in((742,500),(822,482)): f=1 if sx<780 else -1; z=p.poly([(sx-f*22,sy-10),(sx+f*21,sy+4),(sx+f*13,sy+10),(sx-f*12,sy+7)],soft=1); p.glow(z,['d8a0ff','8a3ae0','3a1a7a'],(5,16,50),(.8,.6,.5)); p.add(z,'ffffff',1.7)
    p.a*=np.where(p.Y>1372,.25,1.)[...,None]; p.add(np.exp(-((p.Y-1372)/1.4)**2)*np.exp(-((p.X-330)/330)**2),'ffb070',.8); m=mask(p,'hero_hellfire_samurai__parry__0.3',4,322,1374); p.cover(m,'030205'); rim(p,m,w=1.6,k=1.15)
    x,y=452,1176; D=np.hypot(p.X-x,p.Y-y); 
    for R,k,wd in((150,.35,1.2),(104,.6,1.5),(62,1.2,2.2)): p.add(np.exp(-((D-R)/wd)**2),'ffc060',k*1.5); p.add(np.exp(-np.abs(D-R)/(R*.11)),'ff8a3a',k*.35)
    flare(p,x,y,420,k=.8); words(p,'Wait for it.',150,540,1600); return p
def card(p,cx,cy,w,h,kind,hot):
    X,Y=np.abs(p.X-cx)-w/2+26,np.abs(p.Y-cy)-h/2+26; d=np.hypot(np.maximum(X,0),np.maximum(Y,0))+np.minimum(np.maximum(X,Y),0)-26; m=(d<0).astype(np.float32); c='ff8a3a' if hot else '6a62b8'
    p.glow(m,[c,c,c],(6,24,80),(.25,.25,.5) if hot else (.08,.08,.12)); p.cover(m,'07060c'); p.add(np.exp(-np.maximum(np.hypot(p.X-cx,p.Y-cy)/(w*.55),0)**2)*m,'3a1218' if hot else '16142c',1.); l='ffc890' if hot else '8f88d0'; k=1.25 if hot else .55
    p.add(np.exp(-(d/1.6)**2),l,1.5*k); p.add(np.exp(-((d+20)/1.1)**2)*m,l,.8*k); a=np.arctan2(p.Y-cy,p.X-cx); D=np.hypot(p.X-cx,p.Y-cy); r=w*.27; p.add(np.exp(-((D-r)/1.6)**2)*m,l,1.3*k); p.add(np.exp(-((np.abs((a*12/np.pi)%1-.5)-.0)*D*.26/1.3)**2)*(D>r+12)*(D<r+12+22*(1+(np.floor(a*12/np.pi)%2)))*m,l,.9*k)
    if kind==0: z=p.poly(*[[(x,y) for x,y in q] for q in sword_poly(cx,cy+r*.78,cy-r*.28,r*.11)])
    elif kind==1: z=p.poly(smooth([(cx-r*.72,cy),(cx,cy-r*.5),(cx+r*.72,cy),(cx,cy+r*.42)]))*(D>r*.26)+(D<r*.13)
    else: q=np.hypot(p.X-cx-r*.24,p.Y-cy+r*.12); z=((D<r*.62)&(q>r*.56)).astype(np.float32)
    p.add(z*m,l,1.35*k)
def s3():
    p=Pic(1080,1920); fog(p,540,900,620,'2a1020',1.); card(p,196,960,282,470,2,False); card(p,884,960,282,470,1,False); card(p,540,900,316,526,0,True)
    g=np.random.default_rng(3)
    for x,y0,L in((468,1163,120),(530,1163,230),(604,1163,70)): t=np.clip((p.Y-y0)/L,0,1); w=5.5*(1-t*.55)+3.2*np.exp(-((p.Y-y0-L)/9)**2); z=((np.abs(p.X-x)<w)&(p.Y>y0)&(p.Y<y0+L+6)).astype(np.float32); z=nd.gaussian_filter(z,1.); p.glow(z,['d0342e','8c1720','5a0f16'],(4,14,40),(.3,.3,.3)); p.cover(z,'c02428'); p.add(z*np.exp(-((p.X-x+2)/1.6)**2),'ffb0a0',.8)
    words(p,'Take one.',138,540,250); words(p,'Pay later.',138,540,1530,glow='d0342e',col='ffb89a'); return p
def s4():
    p=Pic(1080,1920); fog(p,540,700,760,'12142c',.9); g=np.random.default_rng(12); C=[('ff6a3a','a8281a'),('b080ff','4a2a9a'),('70e0ff','1a5a8a'),('ff5058','8c1720'),('ffd070','9a5a1a'),('80ff9a','1a7a3a')]; P=[]
    for _ in range(4000):
        x,y=g.uniform(70,1010),g.uniform(430,1230); s=.45+.75*(y-430)/800+g.uniform(-.1,.12)
        if all(np.hypot(x-a,(y-b)*1.5)>84*(s+t)*.95 for a,b,t in P): P.append((x,y,s))
        if len(P)==19: break
    for i,(x,y,s) in enumerate(P):
        c,h=C[int(g.integers(6))]; tilt=g.uniform(-.25,.25); sl=g.uniform(.15,.6); f=.5+.5*(y-430)/800; Z=0
        for sx in(-1,1):
            e=[(sx*9,2),(sx*31,-10*sl-5),(sx*28,3),(sx*17,8)] if i%4 else [(sx*(20+np.cos(a)*7),np.sin(a)*7) for a in np.linspace(0,6.28,16)]; Z=Z+p.poly([(x+(u*np.cos(tilt)-v*np.sin(tilt))*s,y+(u*np.sin(tilt)+v*np.cos(tilt))*s) for u,v in e],soft=.7)
        p.glow(Z,[c,h,h],(3*s,10*s,30*s),(.7*f,.5*f,.35*f)); p.add(Z,c,1.1*f); p.add(Z,'ffffff',.5*f)
    fog(p,540,1480,230,'e08a3a',1.1,5,120,1.7); p.add(np.exp(-(np.hypot((p.X-540),(p.Y-1532)*4.4)/260)**2),'ffb45a',.55); m=mask(p,'hero_aldric_veyr__skill_bulwark__0.6',4,540,1540); p.cover(m,'060307'); rim(p,m,w=1.6,k=1.2,cold='ffc070'); words(p,'Count the eyes.',132,540,150); words(p,'Then count again.',92,540,1668,glow='8f86ff',col='cfc8e8'); return p
def s5():
    p=Pic(1080,1920); n=fbm(p.X,p.Y,3,70); base=1330; R=640; cx=540; hw=330; top=760; arch=lambda e:((np.abs(p.X-cx)<hw+e)&(p.Y<base)&((p.Y>=top)|((np.hypot(p.X-(cx-hw),p.Y-top)<2*hw+e)&(np.hypot(p.X-(cx+hw),p.Y-top)<2*hw+e)))).astype(np.float32); p.add((p.Y<base)*np.exp(-(np.hypot(p.X-cx,p.Y-900)/640)**2)*(.2+n),'241c3a',.8); A=arch(0)
    for e,k in((64,.5),(40,.7),(16,.9)): a=nd.gaussian_filter(arch(e),1.2*Q); gg=nd.gaussian_gradient_magnitude(a,1.2*Q); p.cover(arch(e),'07060c',.8); p.add(gg/gg.max(),'8f86c8',.5*k); 
    p.cover(A,'060509'); pl=np.exp(-((((p.X-cx)/82)%1-.5)*82/1.6+41/1.6*0)**2)*0; p.add(A*(n*.5)*np.exp(-np.abs(p.X-cx)/210),'5a2a1a',.8)
    for y in(720,960,1200): z=((np.abs(p.Y-y)<13)&(np.abs(p.X-cx)>44)&(np.abs(p.X-cx)<hw-14)).astype(np.float32); z=nd.gaussian_filter(z,1.5*Q); gy,_=np.gradient(z); p.cover(z,'0a080e',.8); p.add(np.clip(gy,0,1)/max(gy.max(),1e-6)*np.exp(-np.abs(p.X-cx)/200),'ffa060',.7)
    ht=np.clip((p.Y-250)/500,0,1); w=9+13*ht; sl=nd.gaussian_filter(((np.abs(p.X-cx-0)<w)&(p.Y>232)&(p.Y<base)).astype(np.float32)*A,1.2); p.glow(sl,['ffe0b0','ff8a3a','a8281a'],(6,28,110),(.7,.65,.75)); p.a=p.a*(1-sl[...,None])+sl[...,None]*c3('fff4dc')*1.7
    fl=(p.Y>=base)*np.exp(-(((p.X-cx)/(20+(p.Y-base)*.62)))**2)*np.exp(-(p.Y-base)/300); p.a*=np.where(p.Y>=base,.35,1.)[...,None]; p.add(fl,'ff9a4a',1.); p.add(fl**3,'fff0d0',.6); p.add(np.exp(-((p.Y-base)/1.5)**2)*np.exp(-((p.X-cx)/360)**2),'ffb070',.7)
    for i,(y,l) in enumerate(((800,118),(838,136),(876,130),(914,104))):   # what holds the leaf from within
        q=smooth([(cx+60,y-13),(cx-8,y-16),(cx-l*.42,y-15),(cx-l*.72,y-3),(cx-l,y+24),(cx-l*.74,y+13),(cx-l*.4,y+7),(cx-6,y+11),(cx+60,y+13)]); z=p.poly(q)*(p.X<cx+w+1); p.cover(z,'020103'); gy,gx=np.gradient(nd.gaussian_filter(z,1.3*Q)); p.add(np.clip(gx*0+gy,0,1)/gy.max()*np.exp(-np.abs(p.X-cx)/90),'ffb070',.9)
    m=mask(p,'hero_valeria_veyr__counter__0.8',4,540,1500); fogm=nd.gaussian_filter(m,1); sh=mask(p,'hero_valeria_veyr__counter__0.8',4,540,1500,down=True)*np.exp(-(p.Y-1500)/110)*(p.Y>1500); p.cover(sh,'020103',.8); p.cover(m,'030205'); rim(p,m,w=1.6,k=1.05,cold='ffb070',top=.9); words(p,'Something knocked.',122,540,1690); return p
J={'f':(feat,'feature/feature_1024x500'),'1':(s1,'screenshot/1_who_is_looking_back'),'2':(s2,'screenshot/2_wait_for_it'),'3':(s3,'screenshot/3_take_one'),'4':(s4,'screenshot/4_count_the_eyes'),'5':(s5,'screenshot/5_something_knocked')}
if __name__=='__main__':
    for k in sys.argv[2]: f,n=J[k]; o=f().out(); o.save(f'{OUT}/{n}.png'); print('ok',n,o.size)
