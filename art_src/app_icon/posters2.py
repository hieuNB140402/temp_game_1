import sys
from solid import *
from logos2 import flames,FIRE,COLD
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]
def spr(n): 
    a=np.array(Image.open(f'{HERE}/cells/{n}.png').convert('RGBA')); l,k=nd.label(a[...,3]>0,np.ones((3,3))); z=nd.sum(a[...,3]>0,l,range(1,k+1)); a[~np.isin(l,1+np.where(z>25)[0])]=0; return a
def fr(n): return Image.open(f'{HERE}/frames/{n}.png').convert('RGB')
def title(s,px,z=2,warm=('5a2c1a','a8623a','dba876','f6dcb0','fff4dc','ffffff'),cold=('241a2c','4a3a50','8a7884','c4b4ae','ece0d0','ffffff'),wid=5,glow=None):
    """letters cut from metal; z = size of a pixel"""
    m=np.pad(text(s,px,900),12); n=bevel(m,wid); n=grit(n,.12,len(s)); w,c=light(n,np.ones(m.shape),(-.5,.75,.55),(.6,-.6,.3),spec=9); a=np.zeros((*m.shape,3),np.uint8); e=grow(shift(m,0,3),3,True)|grow(m,3,True)
    if glow: put(a,grow(e,2),glow)
    put(a,e,'08050a'); shade(a,m,w*1.02,c*.95,list(warm),list(cold),.5,.12); al=(grow(e,2) if glow else e)*255
    return Image.fromarray(np.dstack([a,al]).astype(np.uint8),'RGBA').resize((m.shape[1]*z,m.shape[0]*z),0)
def small(s,px,col,z=2,line='08050a',gothic=False):
    m=np.pad(text(s,px,800,gothic),5); a=np.zeros((*m.shape,3),np.uint8); e=grow(m,2,True); put(a,e,line); put(a,m,col); return Image.fromarray(np.dstack([a,e*255]).astype(np.uint8),'RGBA').resize((m.shape[1]*z,m.shape[0]*z),0)
def put_mid(O,t,x,y): O.paste(t,(int(x-t.width/2),int(y)),t)
def fade(O,y0,y1,col='07060a',up=True,z=4):
    """a dithered darkening from y0 (full) to y1 (none)"""
    w,h=O.size; Y=(np.arange(h//z)+.5)*z; v=np.clip((y1-Y)/(y1-y0),0,1)**.8; m=np.repeat(v[:,None],w//z,1)*1.06>np.tile(B4,(h//z//4+1,w//z//4+1))[:h//z,:w//z]; O.paste(rgb(col),(0,0),Image.fromarray((m*255).astype(np.uint8)).resize((w//z*z,h//z*z),0).crop((0,0,w,h)))
def star(img,X,Y,cx,cy,size,tilt=.25):
    u=(X-cx)*np.cos(tilt)-(Y-cy)*np.sin(tilt); v=(X-cx)*np.sin(tilt)+(Y-cy)*np.cos(tilt); d=np.hypot(u,v); k=np.arctan2(v,u)
    for z,o,col in((1.08,size*.075,'7a1a18'),(1.04,size*.05,'e0561e'),(1.,size*.026,'ffc85a'),(.93,0,'ffffff')):
        q=size*.033+o; st=((np.abs(u)/(size*z))**.8+(np.abs(v)/q)**.8<1)|((np.abs(u)/q)**.8+(np.abs(v)/(size*.7*z))**.8<1)|(d<size*.1+o)
        for a,l,wd in((.62,.5,.6),(-.5,.42,.6),(2.35,.36,.7),(-2.2,.56,.5),(1.2,.3,.6),(2.9,.33,.6)): L=l*size*z+o; w=np.abs((k-a+np.pi)%(2*np.pi)-np.pi); st|=(w*np.maximum(d,1)<(wd*size*.04+o*.7)*(1-d/L))&(d<L)
        put(img,st,col)
def figure(O,n,k,x,y,flip=False,line='08050a',flat=None,rim=None,lift=1.,core=False):
    s=spr(n); s=np.pad(s,((3,3),(3,3),(0,0))); m=s[...,3]>0; c=(np.clip((s[...,:3]/255.)**(1/lift)*(1+(lift-1)*.5),0,1)*255).astype(np.uint8)
    if flat:
        hot=m&(s[...,0]>190)&(s[...,2]<90)&core; o=c.copy(); c[m]=rgb(flat); c[hot]=o[hot]
    e=grow(m,1); a=np.zeros_like(c); put(a,e,line)
    if rim: r=grow(e,1); put(a,r&~e,rim); e=r
    a[m]=c[m]; im=Image.fromarray(np.dstack([a,e*255]).astype(np.uint8),'RGBA')
    if flip: im=im.transpose(0)
    im=im.resize((im.width*k,im.height*k),0); O.paste(im,(int(x),int(y)),im)
# the feature: two blades meet ----------------------------------------------------------------------
def feat():
    w,h=256,125; X,Y=grid(w,h); cx,cy=119,34; D=np.hypot(X-cx,Y-cy); warm=ramp(np.clip(1.12-D/165,0,1),['0c0509','220a12','4a1018','8a2220','c84a26'],.9); cold=ramp(np.clip(1.05-D/165,0,1),['08070f','141226','26214a','453a78','6a5cae'],.9); side=(X-cx)+(Y-cy)*.35<0
    img=np.where(side[...,None],warm,cold); C=np.maximum(flames(cx,cy,1,1,1,3)*0+0,0)
    a=np.arctan2(Y-cy,X-cx)/(2*np.pi)*90%90; g=np.random.default_rng(12); L=46+(g.random(90)**1.7)*34; i=np.floor(a).astype(int)%90; f=a%1; C=np.maximum(L[i]*(1-f)**1.2,L[(i+1)%90]*f**1.2)*.5+42; v=np.clip((C-D)/np.maximum(C-44,1),0,1); q=D<C; fl=np.where(side[...,None],ramp(v,FIRE,.7),ramp(v,COLD,.7)); img[q]=fl[q]; put(img,D<44,'060308')
    for _ in range(120):
        x,y=int(g.uniform(0,w)),int(g.uniform(0,h)); l=int(g.integers(1,4)); img[y:y+1,x:x+l]=rgb((['f79a34','ffd872','e0561e'] if x<cx else ['aaa6ee','7a70cc','dcdcff'])[g.integers(3)])
    O=Image.fromarray(img).resize((1024,500),0)
    P=[(0,372),(120,372),(150,346),(182,404),(212,372),(330,372),(380,396),(476,90),(560,432),(606,372),(700,372),(738,336),(776,412),(806,372),(1024,372)]
    for wd,col in((26,'1a060c'),(18,'a81c28'),(10,'ff5a48'),(4,'fff4e4')):
        m=Image.new('L',(512,250)); ImageDraw.Draw(m).line([(a/2,b/2) for a,b in P],fill=255,width=wd//2,joint='curve'); O.paste(rgb(col),(0,0),m.resize((1024,500),0))
    X2,Y2=grid(512,250); A=np.array(O.resize((512,250),0))
    for _ in range(90):
        an=g.uniform(0,6.283); r=g.uniform(30,170); l=g.uniform(3,14); col=rgb(['ffd872','fff8dc','f79a34'][g.integers(3)])
        for t in np.linspace(0,1,16):
            x,y=int(238+np.cos(an)*(r+l*t)),int(40+np.sin(an)*(r+l*t)*.8)
            if 0<x<510 and 0<y<248: A[y,x:x+2]=col
    O=Image.fromarray(A).resize((1024,500),0)
    figure(O,'enemy_veyrath__atk_scythe_1__0.7',5,462,-22,rim='aaa6ee',lift=1.45); figure(O,'hero_hellfire_samurai__parry__0.3',6,88,60,rim='f79a34',lift=1.15)
    A=np.array(O.resize((512,250),0)); star(A,X2,Y2,238,40,104); O=Image.fromarray(A)
    O=O.resize((1024,500),0); put_mid(O,title('Blade Pulse',88,2,wid=7),512,318); return O
# 1 not yet ----------------------------------------------------------------------------------------------
def s1():
    f=fr('n_wait'); O=Image.new('RGB',(1080,1920)); O.paste(f.crop((128,395,668,985)).resize((1080,1180),0),(0,0)); O.paste(f.crop((0,1180,1080,1920)),(0,1180)); fade(O,70,430)
    d=ImageDraw.Draw(O); d.rectangle((0,1168,1080,1184),fill=rgb('08050a')); d.rectangle((0,1174,1080,1177),fill=rgb('c8903c'))
    put_mid(O,title('Parry\u2026 now?',92,2),540,28); put_mid(O,small('Too early, you stand open.',27,'f3e3c3'),540,236); put_mid(O,small('Too late, you stand no more.',27,'ff8a5a'),540,298); return O
# 2 the hand -----------------------------------------------------------------------------------------------
def s2():
    O=Image.new('RGB',(1080,1920),rgb('0a070c')); b=np.array(fr('n_beat')); t=b[560:680,600:860].astype(int); k=(t[...,2]>t[...,0]+8)&(t[...,2]>45); t[grow(k,4,True)&~((t[...,0]>t[...,2]+25)&(t[...,0]>70))]=(12,10,14); b[560:680,600:860]=t; O.paste(Image.fromarray(b).crop((0,435,1080,1000)),(0,473)); O.paste(fr('n_deck').crop((0,1050,1080,1920)),(0,1050)); fade(O,463,550,'0a070c'); d=ImageDraw.Draw(O); d.rectangle((0,1040,1080,1056),fill=rgb('08050a')); d.rectangle((0,1046,1080,1049),fill=rgb('e8483a'))
    put_mid(O,title('Choose how',92,2),540,18); put_mid(O,title('it ends',92,2,('5a1210','a8281a','e0561e','f79a34','ffe0a0','ffffff')),540,186); return O
# 3 the contract ---------------------------------------------------------------------------------------------
def s3():
    X,Y=grid(270,480); D=np.hypot(X-135,Y-150); O=Image.fromarray(ramp(np.clip(1.05-D/210,0,1),['09060a','16080d','2c0c14','4a121a'],.9)).resize((1080,1920),0)
    p=fr('n_skull').crop((214,632,862,950)).resize((1296,636),0).crop((108,0,1188,636)); O.paste(p,(0,356)); d=ImageDraw.Draw(O)
    for y in(344,992): d.rectangle((0,y,1080,y+12),fill=rgb('08050a')); d.rectangle((0,y+4,1080,y+7),fill=rgb('b3202a'))
    O.paste(fr('n_sign').crop((0,1165,1080,1920)),(0,1165)); put_mid(O,title('Would you',90,2),540,8); put_mid(O,title('sign it?',90,2,('4a0c12','8c1720','d0342e','ff7a5a','ffd8b8','ffffff')),540,172)
    put_mid(O,small('Your hand shakes.',29,'f3e3c3'),540,1016); put_mid(O,small('It must be the cold.',29,'ff8a5a'),540,1080); return O
def pm(pts): im=Image.new('L',(540,960)); ImageDraw.Draw(im).polygon([(a/2,b/2) for a,b in pts],fill=255); return im.resize((1080,1920),0)
def cut(O,l,r):
    for o,c in((15,'08050a'),(9,'e0561e'),(5,'ffe9a0')): O.paste(rgb(c),(0,0),pm([(0,l-o),(1080,r-o),(1080,r+o),(0,l+o)]))
# 4 behind the locks --------------------------------------------------------------------------------------------
def s4():
    O=Image.new('RGB',(1080,1920),rgb('0a070c')); O.paste(fr('n_tree').crop((0,365,1080,1600)),(0,352)); c=Image.new('RGB',(1080,1920)); c.paste(fr('pyre').crop((0,415,1080,1030)),(0,1330)); O.paste(c,(0,0),pm([(0,1450),(1080,1330),(1080,1920),(0,1920)])); cut(O,1450,1330)
    fade(O,300,372,'0a070c'); put_mid(O,title('What waits',88,2),540,10); put_mid(O,title('behind the locks?',72,2,('5a1210','a8281a','e0561e','f79a34','ffe0a0','ffffff')),540,176); return O
# 5 who is this -------------------------------------------------------------------------------------------------------
def s5():
    X,Y=grid(270,480); O=Image.new('RGB',(1080,1920)); E=[(-80,-80),(690,570),(1210,1330),(2000,2000)]
    B=[('enemy_syzareth__idle__0.4',10,-190,118,['0c0509','2a0a10','6a1519','b8361e','f28a2e'],None,(540,330)),('enemy_syzareth__atk_closing_2__0.6',10,-10,585,['0a0a16','1a1a38','34346a','6a68b0','b4b0ec'],None,(560,820)),('enemy_auremont__idle__0.5',10,120,1290,['3a1408','a8461a','f2a238','ffe08a','fffbe8'],'0a0508',(540,1560))]
    for i,(n,k,x,y,c,flat,(cx,cy)) in enumerate(B):
        D=np.hypot(X-cx/4,Y-cy/4); a=np.arctan2(Y-cy/4,X-cx/4)*18; b=ramp(np.clip(1.05-D/(165 if i<2 else 210)+.10*(np.sin(a)>.55),0,1),c,.9); L=Image.fromarray(b).resize((1080,1920),0); figure(L,n,k,x,y,flat=flat,core=False,line='08050a' if not flat else 'fff4c0'); 
        (a0,a1),(b0,b1)=E[i],E[i+1]; O.paste(L,(0,0),pm([(0,a0),(1080,a1),(1080,b1),(0,b0)]))
    cut(O,*E[1]); cut(O,*E[2]); q=title('Kill it.',84,2); O.paste(q,(20,20),q); q=title('Kill it again.',76,2); O.paste(q,(1070-q.width,1050),q); put_mid(O,title('Then who is this?',70,2,('4a0c12','8c1720','d0342e','ff7a5a','ffd8b8','ffffff')),540,1740); return O
J={'f':(feat,'feature/feature_1024x500'),'1':(s1,'screenshot/1_parry_now'),'2':(s2,'screenshot/2_choose_how_it_ends'),'3':(s3,'screenshot/3_would_you_sign'),'4':(s4,'screenshot/4_behind_the_locks'),'5':(s5,'screenshot/5_then_who_is_this')}
if __name__=='__main__':
    for k in sys.argv[2]: f,n=J[k]; o=f(); o.convert('RGB').save(f'{OUT}/{n}.png'); print('ok',n,o.size)
