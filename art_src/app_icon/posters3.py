"""The third set: no figure is ever enlarged. Real screens stand 1:1, figures at 3 or 4 points a pixel (the game shows 5); ground, light and letters are drawn smooth."""
import sys
from solid import *
from logos2 import FIRE,COLD
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]; Q=2   # everything smooth is drawn Q times as large
RED2=['4a0c12','8c1720','d0342e','ff7a5a','ffd8b8','ffffff']; FIR2=['5a1210','a8281a','e0561e','f79a34','ffe0a0','ffffff']; IVO=['5a2c1a','a8623a','dba876','f6dcb0','fff4dc','ffffff']; SHD=['241a2c','4a3a50','8a7884','c4b4ae','ece0d0','ffffff']
def G(m,n): return nd.distance_transform_edt(~m)<=n
def fr(n): return Image.open(f'{HERE}/frames/{n}.png').convert('RGB')
def down(a): im=Image.fromarray(a); return im.resize((im.width//Q,im.height//Q),Image.LANCZOS)
def field(w,h): y,x=np.mgrid[0:h*Q,0:w*Q]; return (x+.5)/Q,(y+.5)/Q
def flame(X,Y,cx,cy,r,amp,seed,n):
    g=np.random.default_rng(seed); a=np.arctan2(Y-cy,X-cx)/(2*np.pi)*n%n; L=(g.random(n)**1.7)*amp+amp*.16; i=np.floor(a).astype(int)%n; f=a%1; return r+np.maximum(L[i]*(1-f)**2.3,L[(i+1)%n]*f**2.3)
def eclipse(img,X,Y,cx,cy,r,amp,seed=4,n=72,split=True):
    D=np.hypot(X-cx,Y-cy); C=np.maximum(flame(X,Y,cx,cy,r,amp,seed,n),flame(X,Y,cx,cy,r,amp*.55,seed+9,n*2+7)); v=np.clip((C-D)/np.maximum(C-r,1),0,1); f=D<C; a=ramp(v,FIRE,.7)
    if split: a=np.where((X<cx)[...,None],a,ramp(v,COLD,.7))
    img[f]=a[f]; put(img,D<r,'060308')
def title(s,px,warm=IVO,wid=9,rough=.2):
    m=np.pad(text(s,px*Q,900),14*Q); d=np.minimum(nd.distance_transform_edt(m),wid*Q); d=nd.gaussian_filter(d,.8*Q); gy,gx=np.gradient(d); n=np.stack([-gx,gy,np.full(m.shape,.62)],-1); g=np.random.default_rng(3); n+=(nd.gaussian_filter(g.normal(0,1,m.shape),2*Q)*rough*Q)[...,None]*V(1,.7,0); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    w,c=light(n,np.ones(m.shape),(-.5,.75,.55),(.6,-.6,.3),spec=9); a=np.zeros((*m.shape,3),np.uint8); e=G(m,5*Q)|G(shift(m,0,5*Q),5*Q); put(a,e,'08050a'); shade(a,m,w*1.02,c*.95,list(warm),SHD,.5,.12); return down(np.dstack([a,(e*255).astype(np.uint8)]))
def small(s,px,col): 
    m=np.pad(text(s,px*Q,800,False),6*Q); a=np.zeros((*m.shape,3),np.uint8); e=G(m,3*Q); put(a,e,'08050a'); put(a,m,col); return down(np.dstack([a,(e*255).astype(np.uint8)]))
def mid(O,t,x,y): O.paste(t,(int(x-t.width/2),int(y)),t)
def fade(O,y0,y1,col='07060a'):
    w,h=O.size; v=np.clip((y1-np.arange(h))/(y1-y0),0,1); v=v*v*(3-2*v); O.paste(rgb(col),(0,0),Image.fromarray(np.repeat((v*255).astype(np.uint8)[:,None],w,1)))
def fig(O,n,k,cx,feet,flip=False,rim=None,flat=None,lift=1.,glow=None):
    s=np.array(Image.open(f'{HERE}/cells/{n}.png').convert('RGBA')); l,q=nd.label(s[...,3]>0,np.ones((3,3))); z=nd.sum(s[...,3]>0,l,range(1,q+1)); s[~np.isin(l,1+np.where(z>25)[0])]=0
    if flip: s=s[:,::-1]
    p=14; s=np.repeat(np.repeat(np.pad(s,((p,p),(p,p),(0,0))),k,0),k,1); m=s[...,3]>0; c=(np.clip((s[...,:3]/255.)**(1/lift)*(1+(lift-1)*.5),0,1)*255).astype(np.uint8)
    if flat: c[m]=rgb(flat)
    x,y=int(cx-s.shape[1]/2),int(feet-s.shape[0]+p*k); d=nd.distance_transform_edt(~m)
    if glow: g=np.clip(1-d/(p*k*.9),0,1)**2*200; O.paste(rgb(glow),(x,y),Image.fromarray(np.where(m,0,g).astype(np.uint8)))
    if rim: O.paste(rgb(rim),(x,y),Image.fromarray(((d<=k+1.5)*255).astype(np.uint8)))
    O.paste(rgb('08050a'),(x,y),Image.fromarray(((d<=k*.6)*255).astype(np.uint8))); O.paste(Image.fromarray(c),(x,y),Image.fromarray((m*255).astype(np.uint8)))
def lines(O,items):
    w,h=O.size; 
    for pts,wd,col in items:
        m=Image.new('L',(w*Q,h*Q)); ImageDraw.Draw(m).line([(a*Q,b*Q) for a,b in pts],fill=255,width=int(wd*Q),joint='curve'); O.paste(rgb(col),(0,0),m.resize((w,h),Image.LANCZOS))
def pm(pts): im=Image.new('L',(2160,3840)); ImageDraw.Draw(im).polygon([(a*2,b*2) for a,b in pts],fill=255); return im.resize((1080,1920),Image.LANCZOS)
def cut(O,l,r):
    for o,c in((13,'08050a'),(8,'e0561e'),(4,'ffe9a0')): O.paste(rgb(c),(0,0),pm([(0,l-o),(1080,r-o),(1080,r+o),(0,l+o)]))
def dust(O,seed,n,box,warm,cold,split):
    g=np.random.default_rng(seed); L=Image.new('RGBA',(O.width*2,O.height*2)); d=ImageDraw.Draw(L)
    for _ in range(n):
        x,y=g.uniform(box[0],box[2]),g.uniform(box[1],box[3]); r=g.uniform(1.,3.4); c=(warm if x<split else cold)[g.integers(3)]; d.line([(x*2,y*2),(x*2+r*3,y*2-r*4)],fill=(*rgb(c),int(g.uniform(110,255))),width=int(r*1.3)+1)
    L=L.resize(O.size,Image.LANCZOS); O.paste(L,(0,0),L)
WA,CO=['f79a34','ffd872','e0561e'],['aaa6ee','7a70cc','dcdcff']
# the feature ---------------------------------------------------------------------------------------------
def feat():
    X,Y=field(1024,500); D=np.hypot(X-512,Y-226); L=X<512; k=np.clip(1.08-D/640,0,1); img=np.where(L[...,None],ramp(k,['0c0509','200a11','42101a','7a1d20','b43c24'],.9),ramp(k,['08070f','121124','232046','3c3470','5a4e9c'],.9)); eclipse(img,X,Y,512,226,204,124,12,96)
    g=np.random.default_rng(5); xs=np.linspace(0,1024,60); e=np.interp(X[0],xs,448+14*np.sin(xs/90)+g.normal(0,4,60)+np.abs(xs-512)/512*-16); gd=Y>e; v=np.clip(.55-(Y-e)/90,0,1); img[gd]=np.where(L[...,None],ramp(v,['08050a','1c0b10','4a1a18'],.9),ramp(v,['08050a','121024','2e2a58'],.9))[gd]; O=down(img)
    P=[(0,392),(262,392),(286,366),(312,420),(338,392),(400,392),(428,404),(512,24),(596,430),(630,392),(690,392),(716,360),(746,424),(770,392),(1024,392)]
    lines(O,[(P,17,'1a060c'),(P,11,'a81c28'),(P,6,'ff5a48'),(P,2.4,'fff4e4')]); dust(O,2,150,(0,0,1024,470),WA,CO,512)
    m=Image.new('L',(2048,1000)); d=ImageDraw.Draw(m); T=[(0,276),(40,272),(96,279),(150,274),(210,281),(262,277),(292,284),(280,300),(236,306),(214,326),(150,322),(118,344),(60,338),(30,362),(0,366)]; d.polygon([(a*2,b*2) for a,b in T],fill=255); O.paste(rgb('0c0509'),(0,0),m.resize((1024,500),Image.LANCZOS)); lines(O,[(T[:7],3,'f79a34')])
    fig(O,'enemy_syzareth__atk_closing_2__0.6',3,860,478,rim='aaa6ee',glow='5a4e9c',lift=1.15)
    fig(O,'hero_althea_cineris__idle__0.15',3,76,274,rim='f79a34',glow='a8281a',lift=1.15); fig(O,'hero_valeria_veyr__idle__0.4',3,206,282,rim='f79a34',glow='a8281a',lift=1.05); fig(O,'hero_aldric_veyr__idle__0.4',3,74,478,rim='f79a34',glow='a8281a',lift=1.1); fig(O,'hero_hellfire_samurai__parry__0.3',3,238,480,rim='ffd872',glow='e0561e',lift=1.1)
    mid(O,title('Blade',142,wid=8,rough=.12),512,80); mid(O,title('Pulse',142,wid=8,rough=.12),512,208); return O
# 1 -----------------------------------------------------------------------------------------------------------
def s1():
    f=fr('n_wait'); O=Image.new('RGB',(1080,1920),rgb('07060a')); O.paste(f.crop((0,420,1080,1920)),(0,420)); fade(O,425,610); mid(O,title('Parry\u2026 now?',176,wid=10),540,48); mid(O,small('Too early, you stand open.',54,'f3e3c3'),540,266); mid(O,small('Too late, you stand no more.',54,'ff8a5a'),540,340); return O
def s2():
    O=Image.new('RGB',(1080,1920),rgb('0a070c')); b=np.array(fr('n_beat')); t=b[560:680,600:860].astype(int); k=(t[...,2]>t[...,0]+8)&(t[...,2]>45); t[G(k,4)&~((t[...,0]>t[...,2]+25)&(t[...,0]>70))]=(12,10,14); b[560:680,600:860]=t
    O.paste(Image.fromarray(b).crop((0,435,1080,1000)),(0,473)); O.paste(fr('n_deck').crop((0,1050,1080,1920)),(0,1050)); fade(O,463,560,'0a070c'); lines(O,[([(0,1047),(1080,1047)],12,'08050a'),([(0,1047),(1080,1047)],3,'e8483a')]); mid(O,title('Choose how',176,wid=10),540,38); mid(O,title('it ends',176,FIR2,10),540,216); return O
def s3():
    X,Y=field(1080,1920); D=np.hypot(X-540,Y-640); a=np.arctan2(Y-640,X-540)*22; O=down(ramp(np.clip(.98-D/760+.07*(np.sin(a)>.5),0,1),['08050a','16080d','300c14','5c141c','8a1c22'],.9)); p=fr('n_skull').crop((206,628,872,955))
    lines(O,[([(200,424),(880,424),(880,765),(200,765),(200,424)],22,'08050a'),([(200,424),(880,424),(880,765),(200,765),(200,424)],8,'b3202a')]); O.paste(p,(207,431)); fade2=Image.new('L',(1080,1920)); v=np.clip((np.arange(1920)-960)/150,0,1); O.paste(rgb('101114'),(0,0),Image.fromarray(np.repeat((v*255).astype(np.uint8)[:,None],1080,1))); O.paste(fr('n_sign').crop((0,1165,1080,1920)),(0,1165))
    mid(O,title('Would you',170,wid=10),540,28); mid(O,title('sign it?',170,RED2,10),540,196); mid(O,small('Your hand shakes.',62,'f3e3c3'),540,822); mid(O,small('It must be the cold.',62,'ff8a5a'),540,908); return O
def s4():
    O=Image.new('RGB',(1080,1920),rgb('0a070c')); O.paste(fr('n_tree').crop((0,365,1080,1600)),(0,376)); c=Image.new('RGB',(1080,1920)); c.paste(fr('pyre').crop((0,415,1080,1030)),(0,1330)); O.paste(c,(0,0),pm([(0,1460),(1080,1340),(1080,1920),(0,1920)])); cut(O,1460,1340); fade(O,360,376,'0a070c'); mid(O,title('What waits',166,wid=10),540,30); mid(O,title('behind the locks?',132,FIR2,8),540,206); return O
def s5():
    X,Y=field(1080,1920); O=Image.new('RGB',(1080,1920)); E=[(-80,-80),(680,590),(1210,1310),(2000,2000)]
    B=[('enemy_syzareth__idle__0.4',690,616,['0c0509','220a10','5a1519','a8341e','e07a2a'],None,'e0561e',(690,330)),('enemy_syzareth__atk_closing_2__0.6',360,1190,['0a0a16','1a1a38','34346a','5e5ca4','9a96dc'],None,'aaa6ee',(360,930)),('enemy_auremont__idle__0.5',540,1800,['3a1408','a8461a','f2a238','ffe08a','fffbe8'],'0a0508','fff4c0',(540,1540))]
    for i,(n,x,feet,c,flat,rim,(cx,cy)) in enumerate(B):
        D=np.hypot(X-cx,Y-cy); a=np.arctan2(Y-cy,X-cx)*18; L=down(ramp(np.clip(1.05-D/(700 if i<2 else 860)+.08*(np.sin(a)>.55),0,1),c,.9)); fig(L,n,4,x,feet,rim=rim,flat=flat,glow=rim); (a0,a1),(b0,b1)=E[i],E[i+1]; O.paste(L,(0,0),pm([(0,a0),(1080,a1),(1080,b1),(0,b0)]))
    cut(O,*E[1]); cut(O,*E[2]); q=title('Kill it.',170,wid=10); O.paste(q,(24,40),q); q=title('Kill it',150,wid=10); O.paste(q,(1040-q.width,860),q); q=title('again.',150,wid=10); O.paste(q,(1040-q.width,1010),q); mid(O,title('Then who is this?',134,RED2,8),540,1752); return O
J={'f':(feat,'feature/feature_1024x500'),'1':(s1,'screenshot/1_parry_now'),'2':(s2,'screenshot/2_choose_how_it_ends'),'3':(s3,'screenshot/3_would_you_sign'),'4':(s4,'screenshot/4_behind_the_locks'),'5':(s5,'screenshot/5_then_who_is_this')}
for k in sys.argv[2]: f,n=J[k]; o=f(); o.convert('RGB').save(f'{OUT}/{n}.png'); print('ok',n,o.size)
