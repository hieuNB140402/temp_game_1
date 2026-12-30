import sys,glob,numpy as np
from px import *
OUT=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__)); BONE='f3e3c3'
def spr(name,k=1,flip=False):
    im=Image.open(f'{HERE}/cells/{name}.png').convert('RGBA'); im=im.resize((im.width*k,im.height*k),0)
    if flip: im=im.transpose(0)
    return np.array(im)
def paste(img,s,x,y,line=None,tint=None,n=1):
    """x middle, y the feet"""
    h,w=img.shape[:2]; x0=int(x-s.shape[1]//2); y0=int(y-s.shape[0]); m=place(w,h,s[...,3]>0,x0,y0); full=np.zeros_like(img)
    a0,b0=max(x0,0),max(y0,0); a1,b1=min(x0+s.shape[1],w),min(y0+s.shape[0],h); full[b0:b1,a0:a1]=s[b0-y0:b1-y0,a0-x0:a1-x0,:3]
    if line: put(img,grow(m,n)&~m,line)
    c=full.astype(float)
    if tint: c=c*(1-tint[1])+np.array(rgb(tint[0]))*tint[1]
    img[m]=c.astype(np.uint8)[m]; return m
def words(img,s,x,y,px,col=BONE,lo='c08a58',line='0a0508',mid=True,drop=2,n=1,gothic=True,track=0,wght=900):
    m=text(s,px,wght,gothic,track); h,w=img.shape[:2]; M=place(w,h,m,int(x-(m.shape[1]//2 if mid else 0)),int(y))
    if line: put(img,grow(shift(M,0,drop),n,True)|grow(M,n,True),line)
    put(img,M,col)
    if lo: put(img,M&~shift(M,0,-max(1,px//24)),lo)
    return m.shape
def corona(X,Y,cx,cy,r,amp,seed,n):
    g=np.random.default_rng(seed); a=np.arctan2(Y-cy,X-cx)/(2*np.pi)*n%n; L=(g.random(n)**1.6)*amp+amp*.18; i=np.floor(a).astype(int)%n; f=a%1
    return r+np.maximum(L[i]*(1-f)**2.2,L[(i+1)%n]*f**2.2)
def blacksun(img,X,Y,cx,cy,r,amp,seed=3,n=60,cols=('8e1b1c','c8371d','ee7a22','ffc65a','fff0c0')):
    D=np.hypot(X-cx,Y-cy); C=corona(X,Y,cx,cy,r,amp,seed,n); f=D<C; img[f]=ramp((C-D)/np.maximum(C-r,1),cols,.8)[f]; put(img,D<r,'0a0508')
def rock(img,X,Y,pts,cols,seed):
    h,w=img.shape[:2]; g=np.random.default_rng(seed); xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; e=np.interp(np.arange(w),xs,ys); st=np.repeat(g.integers(-2,3,w//5+1),5)[:w]; e=np.round(e+st)
    m=Y>e; big=np.kron(g.random((h//7+1,w//9+1)),np.ones((7,9)))[:h,:w]; put(img,m,ramp(np.clip(.75-(Y-e)/70+(big-.5)*.5,0,1),cols)); put(img,m&(Y<e+2),cols[-1]); return m
def embers(img,g,n,box,cols):
    for _ in range(n):
        x=int(g.integers(box[0],box[2])); y=int(g.integers(box[1],box[3])); l=int(g.integers(1,4)); c=rgb(cols[int(g.integers(len(cols)))]); img[y:y+l,x:x+1]=c
# 1 he ate the sun -----------------------------------------------------------------
def s1():
    w,h=270,480; X,Y=grid(w,h); g=np.random.default_rng(1); img=ramp(np.clip(1.12-np.hypot(X-135,(Y-215)*.8)/235,0,1),['0c0509','1d0810','3a0d14','6a1519','a02a1c'])
    blacksun(img,X,Y,135,206,96,44,4,84); s=spr('enemy_syzareth__idle__0.4',2); paste(img,s,135,398,'c8371d',None)
    fog=np.clip((Y-318)/74,0,1); f=ramp(fog,['3a0d14','1d0810','0c0509']); b=np.tile(B4,(h//4+1,w//4+1))[:h,:w]; mk=fog*1.05>b; img[mk]=f[mk]
    rock(img,X,Y,[(0,452),(70,440),(112,424),(170,424),(205,446),(270,456)],['0a0508','1a0b10','32141a','6a2420'],3)
    paste(img,spr('hero_hellfire_samurai__basic_twin__0.6'),141,426,'ffb040')
    embers(img,g,70,(6,150,264,440),['ffc65a','ee7a22','c8371d'])
    words(img,'Blade Pulse',135,20,53,drop=3,n=2); words(img,'He ate the sun.',135,443,17,drop=1,lo=None,gothic=False); words(img,'Take it back.',135,460,17,'ffb040',None,drop=1,gothic=False)
    return img
# 3 four windows --------------------------------------------------------------------
def s3():
    w,h=270,480; X,Y=grid(w,h); g=np.random.default_rng(8)
    bx=(X+np.where(np.floor(Y/12)%2==0,0,11))%22; by=Y%12; tone=np.kron(g.random((h//12+1,w//11+3)),np.ones((12,11)))[:h,:w]
    img=ramp(np.clip(.42+(tone-.5)*.35-(Y/h-.5)*.25,0,1),['0d0c12','181720','24222d','32303c']); put(img,(bx<1)|(by<1),'0b0a10')
    W=[('hero_aldric_veyr__idle__0.4','Aldric',70,('1d2f4a','3f6a8c','8fc0c8','f0d9a0'),('c8903c','f0d9a0')),('hero_hellfire_samurai__idle__0.4','Samurai',200,('5a0f16','b3202a','ee7a22','ffd070'),('8c1720','ffb040')),
       ('hero_althea_cineris__idle__0.15','Althea',70,('2a1450','6a34a8','b98be8','f6e8ff'),('f0c860','8f86d8')),('hero_valeria_veyr__parry','Valeria',200,('3c3a40','8d8580','d8cbb8','fff6e4'),('a3182c','d8cbb8'))]
    for i,(n,nm,cx,c,c2) in enumerate(W):
        y0=113 if i<2 else 319; H=132; hw=56; top=y0+58
        arch=lambda e:(np.abs(X-cx)<hw+e)&(Y<y0+H+e)&((Y>=top)|((np.hypot(X-(cx-hw+0),Y-top)<2*hw+e)&(np.hypot(X-(cx+hw),Y-top)<2*hw+e)&(Y>y0-e-40)))
        gl=arch(0); put(img,arch(7),'0b0a10'); put(img,arch(6),'4a4654'); put(img,arch(6)&~arch(4.6)&(X<cx),'6d6878'); put(img,arch(3),'2a2732'); put(img,arch(1.5),'08070b')
        # panes: rays from a rose behind the head, cut by rings
        ry=y0+66; D=np.hypot(X-cx,Y-ry); A=np.arctan2(Y-ry,X-cx)/(2*np.pi)*20%20; ring=np.floor(D/19); sec=np.floor(A+ring*.5)%20; key=(sec*7+ring*13)%17/17.
        v=np.clip(1.02-D/150+(key-.5)*.42,0,1); put(img,gl,ramp(v,c,.8)); alt=gl&(ring%3==1)&(sec%5==0); put(img,alt,ramp(v,c2,.8))
        put(img,gl&((D%19<1.1)|((np.abs((A+ring*.5)%1-.5)>.5-.55/np.maximum(D/20*2*np.pi,1))&(D>19))),'08070b')
        if n.endswith('parry'): n='hero_valeria_veyr__idle__0.4'
        s=spr(n,2); s=s[:, :]; m=paste(img,s,cx+(0 if 'valeria' not in n else 8),y0+H-4,'08070b',n=2) if 'valeria' not in n else None
        if m is None:
            t=img.copy(); mm=paste(t,s,cx+14,y0+H-4,'08070b',n=2); q=arch(6)|(Y<0); img[:]=np.where(q[...,None],t,img)
        put(img,(np.abs(X-cx)<62)&(np.abs(Y-(y0+H+9))<10),'08070b'); put(img,(np.abs(X-cx)<61)&(np.abs(Y-(y0+H+9))<9),'3a3644'); put(img,(np.abs(X-cx)<61)&(np.abs(Y-(y0+H+.5))<.6),'6d6878')
        words(img,nm,cx,y0+H+4,16,drop=1,lo=None,gothic=False)
        # light that falls on the stones under the window
        if i<2: pass
    words(img,'Four who would',135,10,29,drop=2,n=2); words(img,'not kneel',135,36,29,'ffb040','b3541c',drop=2,n=2)
    return img
# 5 nineteen ways to die ---------------------------------------------------------------
def s5():
    w,h=270,480; X,Y=grid(w,h); g=np.random.default_rng(2); img=ramp(np.clip(1.08-np.hypot(X-135,(Y-170)*.9)/230,0,1),['07080f','0e1424','182440','2a4266','4d7596'])
    D=np.hypot(X-135,Y-150); put(img,D<70,ramp(1.02-D/70*.45,['8fb0c4','c8dce0','f2f6ee'])); 
    rows=[(236,.5,[('veyrath',58),('welltaster',212),('malvok',135)]),(284,.24,[('azkarn',36),('pyre_eater',238),('syzareth',137)]),(326,.1,[('skullbeak',66),('eclipsed_knight',196),('auremont',131)]),
          (364,0,[('sunpiercer',22),('gravelayer',246),('half_given',84),('vaelor',188)]),(398,0,[('eclipse_cantor',28),('bloodmail',74),('gargoyle',122),('lantern_warlock',160),('spearman',200),('kobold_mage',244)])]
    for y,t,L in rows:
        for n,x in L:
            f=glob.glob(f'{HERE}/cells/enemy_{n}__idle__0.png') or glob.glob(f'{HERE}/cells/enemy_{n}__idle__0.*.png'); s=spr(os.path.basename(f[0])[:-4]); paste(img,s,x,y+int(g.integers(-3,4)),'07080f' if t<.05 else ('8fb0c4' if t>.3 else '4d7596'),('3a5c84',t))
        b=np.tile(B4,(h//4+1,w//4+1))[:h,:w]; mk=(np.clip((Y-(y-26))/60,0,1)*(.42 if t else 0)>b); put(img,mk,'182440' if t>.3 else '0e1424')
    r=np.hypot(X-135,(Y-440)*2.1); img[(Y>401)]=ramp(np.clip(.95-r/150,0,1),['07080f','0e1424','2a3040','8a6a3a','e8b860'])[(Y>401)]
    m=np.zeros((h,w),bool); paste(img,spr('hero_aldric_veyr__skill_bulwark__0.6'),133,452,'ffd070')
    words(img,'Nineteen ways',135,10,36,drop=2,n=2); words(img,'to die',135,41,36,'e8483a','8c1720',drop=2,n=2); words(img,'Learn every one.',135,459,17,drop=1,lo=None,gothic=False)
    return img
# the feature graphic -----------------------------------------------------------------
def feat():
    w,h=256,125; X,Y=grid(w,h); g=np.random.default_rng(6); img=ramp(np.clip(1.1-np.hypot((X-128)*.8,Y-60)/120,0,1),['0c0509','1d0810','3a0d14','6a1519','a02a1c'])
    blacksun(img,X,Y,128,60,54,30,4,64); rock(img,X,Y,[(0,112),(60,109),(90,117),(165,117),(200,110),(256,113)],['0a0508','1a0b10','32141a','6a2420'],5)
    paste(img,spr('enemy_syzareth__atk_closing_2__0.6'),217,115,'0a0508'); paste(img,spr('hero_hellfire_samurai__skill_pyre__0.15'),41,112,'0a0508',n=1)
    embers(img,g,46,(4,8,250,108),['ffc65a','ee7a22','c8371d'])
    words(img,'Blade',126,25,40,drop=2,n=2); words(img,'Pulse',126,56,40,drop=2,n=2); return img
# 2 and 4: real fights, at their own size --------------------------------------------------
def fr(n): return Image.open(f'{HERE}/frames/{n}.png').convert('RGB')
def big(s,px,col,z=4,line=None,lo=None,drop=2,n=1):
    m=text(s,px); h,w=m.shape; c=np.zeros((h+12,w+12,3),np.uint8); a=place(w+12,h+12,m,5,5); al=a.copy()
    if line: al=grow(shift(a,0,drop),n,True)|grow(a,n,True); put(c,al,line)
    put(c,a,col); 
    if lo: put(c,a&~shift(a,0,-max(1,px//24)),lo)
    r=np.dstack([c,al*255]).astype(np.uint8); return Image.fromarray(r,'RGBA').resize(((w+12)*z,(h+12)*z),0)
def pmask(pts,z=4):
    im=Image.new('L',(1080//z,1920//z)); ImageDraw.Draw(im).polygon([(x/z,y/z) for x,y in pts],fill=255); return im.resize((1080,1920),0)
def s2():
    X,Y=grid(270,480); g=np.random.default_rng(4); bg=ramp(np.clip(1.03-np.hypot(X-135,Y-230)/520+g.normal(0,.03,(480,270)),0,1),['b79b72','d3bb90','e9d8b4','f1e4c8'],.9); O=Image.fromarray(bg).resize((1080,1920),0); d=ImageDraw.Draw(O); ink=rgb('160c10')
    P=[('parry_0',470,[(44,262),(1036,182),(1036,640),(44,700)],'Read it.',(56,70),'160c10'),('parry_2',470,[(44,760),(1036,700),(1036,1170),(44,1230)],'Parry it.',(-1,1130),'b3202a'),('cross',430,[(44,1320),(1036,1260),(1036,1670),(44,1730)],'End it.',(56,1690),'160c10')]
    for n,top,q,_,_,_ in P:
        m=pmask([(x+(-10 if x<500 else 10),y+(-12 if k<2 else 12)) for k,(x,y) in enumerate(q)]); O.paste(ink,(0,0),m); m2=pmask([(x+22,y+26) for x,y in q]); 
        f=fr(n); y0=min(y for _,y in q); c=Image.new('RGB',(1080,1920)); c.paste(f.crop((0,top,1080,top+600)),(0,y0)); O.paste(c,(0,0),pmask(q))
    for *_,s,(x,y),col in P: t=big(s,46,col,line='f1e4c8',n=3,drop=0); O.paste(t,(x if x>0 else 1040-t.width,y),t)
    return O
def s4():
    O=Image.new('RGB',(1080,1920)); k=130; B=[('sword',0,375),('crescent',470,400),('pyre',900,480),('star',1310,250)]; edges=[-200,590,1010,1400,2200]
    for i,(n,y,top) in enumerate(B):
        c=Image.new('RGB',(1080,1920),(232,24,32) if n=='star' else (0,0,0)); c.paste(fr(n).crop((0,top,1080,top+(1000 if n=='star' else 640))),(0,y)); a,b=edges[i],edges[i+1]; s=1 if i%2==0 else -1; q=-s
        up=(a+k/2*q*-1 if i else a,a-k/2*q*-1 if i else a); sl=lambda e,j:(e-k/2,e+k/2) if j%2 else (e+k/2,e-k/2)
        (l0,r0),(l1,r1)=sl(a,i),sl(b,i+1); O.paste(c,(0,0),pmask([(0,l0),(1080,r0),(1080,r1),(0,l1)]))
    for j in(1,2,3):
        l,r=(edges[j]-k/2,edges[j]+k/2) if j%2 else (edges[j]+k/2,edges[j]-k/2); O.paste(rgb('0a0508'),(0,0),pmask([(0,l-14),(1080,r-14),(1080,r+16),(0,l+16)])); O.paste(rgb('fff6dc'),(0,0),pmask([(0,l-1),(540,(l+r)/2-10),(1080,r-1),(1080,r+1),(540,(l+r)/2+10),(0,l+1)]))
    t=big('Every skill',47,BONE,line='0a0508',lo='c08a58',n=2); O.paste(t,((1080-t.width)//2,1560),t); t=big('leaves a scar',47,BONE,line='0a0508',lo='c08a58',n=2); O.paste(t,((1080-t.width)//2,1715),t); return O
J={'1':lambda:save(s1(),4,f'{OUT}/screenshot/1_he_ate_the_sun.png'),'3':lambda:save(s3(),4,f'{OUT}/screenshot/3_four_heroes.png'),'5':lambda:save(s5(),4,f'{OUT}/screenshot/5_nineteen_ways.png'),'f':lambda:save(feat(),4,f'{OUT}/feature/feature_1024x500.png'),
   '2':lambda:s2().save(f'{OUT}/screenshot/2_read_parry_end.png'),'4':lambda:s4().save(f'{OUT}/screenshot/4_every_skill.png')}
for k in sys.argv[2]: J[k]()
