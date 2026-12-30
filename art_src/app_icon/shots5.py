"""The fifth set: one grid (4 points a cell, the game's own ground), figures cell for cell, and one torn piece of the real interface at its own size."""
import sys
from cellart import *
from logos5 import sky,cathedral
import posters2 as P2
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]; ROOT=os.path.abspath(HERE+'/../../..')
def ground(p,n,dy=0): im=np.array(Image.open(f'{ROOT}/assets/sprites/backgrounds/{n}.png').convert('RGB'),np.float32)/255; im=np.roll(im,dy,0); return im[:p.h,:p.w]**1.5
def spr(n,flip=False,down=False):
    s=np.array(Image.open(f'{HERE}/cells/{n}.png').convert('RGBA')); l,q=nd.label(s[...,3]>0,np.ones((3,3))); z=nd.sum(s[...,3]>0,l,range(1,q+1)); s[~np.isin(l,1+np.where(z>25)[0])]=0
    if flip: s=s[:,::-1]
    return s[::-1] if down else s
def fig(p,n,cx,feet,amb=.06,left=1.,right=.5,warm='ffb060',cold='9a92ff',hot=.0,flip=False,down=False,rip=None,own=.0):
    """a figure in the dark: light only on its edges, hot = its own burning cells stay bright"""
    s=spr(n,flip,down); h,w=s.shape[:2]; x=int(cx-w//2); y=int(feet) if down else int(feet-h); full=np.zeros((p.h,p.w,4),np.float32); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,p.w),min(y+h,p.h); full[y0:y1,x0:x1]=s[y0-y:y1-y,x0-x:x1-x]/255.
    if rip is not None:
        for i in range(p.h): full[i]=np.roll(full[i],int(rip(i)),0)
    m=full[...,3]>.5; c=full[...,:3]**1.4; L=np.full(m.shape,amb,np.float32); T=np.zeros((*m.shape,3),np.float32)
    for q,k in((1,1.),(2,.6),(3,.35),(5,.15)): e=m&~shift(m,q,0); f=m&~shift(m,-q,0); u=m&~shift(m,0,q); T+=(e*left*k)[...,None]*c3(warm)*.5+(f*right*k)[...,None]*c3(cold)*.5+(u*(left+right)*.18*k)[...,None]; L+=e*left*k*.5+f*right*k*.5
    out=c*(L[...,None]*1.6+own)+T*(.25+c); 
    if hot: v=full[...,:3].max(-1); sat=v-full[...,:3].min(-1); H=m&(v>.72)&(sat>.42); H=H&~(nd.uniform_filter(H.astype(np.float32),7)>.5); p.glow(H*1.,['ff8a4a','8c1720'],(2,6),(.12,.1)); out[H]=full[...,:3][H]*1.5*hot
    p.a[m]=out[m]; return m
def ui(n,box,fade=(0,0,0,0),dim=1.):
    im=Image.open(f'{HERE}/frames/{n}.png').convert('RGB').crop(box); w,h=im.size; a=np.ones((h,w)); X=np.arange(w); Y=np.arange(h)[:,None]
    l,t,r_,b=fade; 
    if l: a*=np.clip(X/l,0,1)
    if r_: a*=np.clip((w-1-X)/r_,0,1)
    if t: a*=np.clip(Y/t,0,1)
    if b: a*=np.clip((h-1-Y)/b,0,1)
    g=np.tile(B4,(h//16+1,w//16+1)); g=np.repeat(np.repeat(g,4,0),4,1)[:h,:w]; im=Image.fromarray((np.array(im)*dim).astype(np.uint8)); im.putalpha(Image.fromarray(((a>g*.98)*255).astype(np.uint8))); return im
def paste(O,im,x,y): O.paste(im,(int(x),int(y)),im)
def say(O,s,px,y,warm=None,glow=None): t=P2.title(s,px,2,warm or P2.IVO5,wid=5); paste(O,t,540-t.width//2,y)
P2.IVO5=('5a2c1a','a8623a','dba876','f6dcb0','fff4dc','ffffff'); FIR=('5a1210','a8281a','e0561e','f79a34','ffe0a0','ffffff'); BLO=('3a0a10','7a1620','c0302c','f2705a','ffd0b8','ffffff'); COL=('1c1a3a','3a3668','6e68b0','aaa6ec','dedcff','ffffff')
def s1():
    p=Pic(270,480,'000000'); g=ground(p,'bg_battle'); D=np.hypot((p.X-108),(p.Y-196)*1.1); l=.05+.55*np.exp(-(D/70)**2)+.3*np.exp(-(np.hypot(p.X-190,p.Y-150)/60)**2); l*=np.clip((300-p.Y)/50,0,1); p.a+=g*l[...,None]*np.array([1.,.86,1.05])*1.5; p.add(np.exp(-(np.hypot(p.X-190,p.Y-150)/70)**2),'3a1a6a',.5)
    fig(p,'enemy_veyrath__atk_scythe_1__0.7',178,242,.05,.55,.3,'b080ff','6a5ce0',hot=1.); 
    for x,y in((163,161),(171,160)): z=((np.abs(p.X-x)<2)&(np.abs(p.Y-y)<1.2))*1.; p.glow(z,['c070ff','6a2ac0'],(1,4),(.45,.16)); p.add(z,'ffffff',2)
    fig(p,'hero_hellfire_samurai__parry__0.3',62,242,.10,.45,.6,'ff9a50','ffd890'); cx,cy=101,183; D=np.hypot(p.X-cx,p.Y-cy)
    for R,k in((42,.35),(29,.7),(17,1.3)): p.add((np.abs(D-R)<.75)*1.,'ffc060',k); p.add(np.exp(-np.abs(D-R)/3),'ff8a3a',k*.25)
    flare(p,cx,cy,130,k=.9); p.glow((np.maximum(np.abs(p.X-135)/64,np.abs(p.Y-384)/88)<1)*1.,['c08a30','6a3a10'],(6,26),(.3,.5)); O=pixels(p,4,44); paste(O,ui('n_wait',(548,1180,1072,1908)),278,1172); say(O,'Wait for it.',92,70); return O
def s2():
    p=Pic(270,480,'000000'); g=ground(p,'bg_home'); p.a+=g*(np.exp(-(np.hypot(p.X-135,p.Y-250)/120)**2)*.55+.04)[...,None]*np.array([1.15,.7,.8]); p.add(np.exp(-(np.hypot(p.X-135,p.Y-245)/95)**2)*(.4+fbm(p.X,p.Y,4,50)),'5a1620',.8); n=np.random.default_rng(2)
    for _ in range(60): x,y=int(n.uniform(0,270)),int(n.uniform(60,430)); p.a[y,x]=c3(['ffb060','e0561e','8c1720'][int(n.integers(3))])
    O=pixels(p,4,40); f=Image.open(f'{HERE}/frames/n_sign.png').convert('RGB')
    for x0,w,x,y,d in((22,338,8,760,.42),(724,340,732,760,.42),(370,342,369,690,1.12)):
        c=np.array(f.crop((x0,1172,x0+w,1912)),np.float32); 
        if d>1:
            bd=Image.new('RGB',(w+40,780),rgb('ffb060')); 
        dark=c[430:440,20:30].mean((0,1)); c[352:660]=np.where((np.arange(w)[None,:,None]>16)&(np.arange(w)[None,:,None]<w-16),dark*.8,c[352:660]); im=Image.fromarray(np.clip(c*d,0,255).astype(np.uint8)); 
        if d>1:
            for q,cc in((14,'5a1210'),(9,'c8371d'),(4,'ffc060')): O.paste(rgb(cc),(x-q,y-q,x+w+q,y+740+q))
        O.paste(im,(x,y)); t=P2.title('?',88,2,P2.IVO5 if d>1 else COL,wid=5); 
        if d<1: t.putalpha(t.getchannel('A').point(lambda v:v)); t=Image.blend(Image.new('RGBA',t.size,(8,6,12,0)),t,.6)
        paste(O,t,x+w/2-t.width/2,y+400)
    say(O,'Take one.',92,150); say(O,'Pay later.',92,1610,BLO); return O
def s3():
    p=Pic(270,480,'000000'); g=ground(p,'bg_ch2',0); D=np.hypot(p.X-135,(p.Y-352)*1.6); p.a+=g*(.05+.12*np.exp(-(np.hypot(p.X-135,p.Y-200)/130)**2))[...,None]; p.a*=np.clip((400-p.Y)/110,.15,1)[...,None]; p.add(np.exp(-(np.hypot(p.X-135,p.Y-215)/110)**2),'10283a',.7)
    for n,x,y,k in(('enemy_welltaster__idle__0',214,236,.55),('enemy_pyre_eater__idle__0',52,240,.6),('enemy_half_given__idle__0',150,238,.5),('enemy_azkarn__idle__0',246,300,.6),('enemy_bloodmail__idle__0',112,268,.7),('enemy_eclipsed_knight__idle__0',22,316,.7),('enemy_skullbeak__idle__0',190,310,.8),('enemy_sunpiercer__idle__0',72,322,.85),('enemy_kobold_mage__idle__0',236,352,.9),('enemy_lantern_warlock__idle__0',34,356,.95)):
        if not os.path.exists(f'{HERE}/cells/{n}.png'): n=[f[:-4] for f in sorted(os.listdir(HERE+'/cells')) if f.startswith(n.split('__')[0])][0]
        fig(p,n,x,y,.02,.13*k,.2*k,'3a6a8a','3a6a8a',hot=k); p.add(np.exp(-((p.Y-y)/16)**2)*np.clip((y+14-p.Y)/14,0,1),'081420',.22)
    p.add(np.exp(-(D/62)**2)*np.clip((p.Y-306)/40,0,1),'e08a3a',.95); p.add(np.exp(-(np.hypot(p.X-124,p.Y-318)/46)**2),'c0702a',.35); fig(p,'hero_aldric_veyr__skill_bulwark__0.6',135,372,.35,.9,.8,'ffc070','ffb060',own=.25); O=pixels(p,4,48); e=ui('n_wait',(26,18,586,106)); q=np.array(e); v=q[...,:3].max(-1); k=nd.binary_opening(v>58,iterations=1); k=nd.binary_fill_holes(nd.binary_dilation(k,iterations=3)); q[...,3]=np.where(k,255,0); paste(O,Image.fromarray(q),260,254); say(O,'Count the eyes.',80,64); say(O,'Then count again.',58,1650,COL); return O
def s4():
    p=Pic(270,480,'000000'); cx,hw,top,base=135,82,196,336; n=fbm(p.X,p.Y,3,20); br=((np.floor(p.Y/9)%2)*8+p.X)%16; br=(br<1)|(p.Y%9<1); p.a+=(np.exp(-(np.hypot(p.X-cx,p.Y-220)/150)**2)*(.35+n*.5)*(1-.55*br))[...,None]*c3('2a2444')*.9*(p.Y<base)[...,None]
    arch=lambda e:(np.abs(p.X-cx)<hw+e)&(p.Y<base)&((p.Y>=top)|((np.hypot(p.X-(cx-hw),p.Y-top)<2*hw+e)&(np.hypot(p.X-(cx+hw),p.Y-top)<2*hw+e)))
    for e,c in((15,'0a0812'),(14,'5a5484'),(12.5,'1a1628'),(8,'46406c'),(6.5,'100d1a'),(2,'342e52')): p.cover(arch(e)*1.,c)
    A=arch(0); p.cover(A*1.,'0a070c'); pk=(np.abs(p.X-cx)%14<1); p.add(A*(.35+n*.6)*np.exp(-np.abs(p.X-cx)/34)*(1-.7*pk),'a8401e',.95)
    for y in(170,226,290): z=A&(np.abs(p.Y-y)<4)&(np.abs(p.X-cx)>8); p.cover(z*1.,'08060a'); p.add(z&~shift(z,0,1),'ffa050',.7*1); [p.add((np.hypot(p.X-(cx+s*k),p.Y-y)<1.6)*1.,'ffb060',.8*np.exp(-k/60)) for s in(-1,1) for k in(20,38,56,72)]
    w=1.5+3.6*np.clip((p.Y-70)/120,0,1); sl=(np.abs(p.X-cx)<w)&A&(p.Y>62); p.glow(sl*1.,['ffd080','ff8a3a','8c1720'],(2,8,30),(.6,.6,.6)); p.cover(sl*1.,'fff0c8')
    for y,l in((205,30),(214,35),(223,33),(232,26)): z=p.poly(smooth([(cx+16,y-3.4),(cx-2,y-4.4),(cx-l*.45,y-4),(cx-l*.75,y-1),(cx-l,y+6.5),(cx-l*.72,y+3.6),(cx-l*.4,y+2),(cx-2,y+3),(cx+16,y+3.4)]))>.5; z&=p.X<cx+w+.5; p.cover(z*1.,'040205'); p.add(z&~shift(z,0,1),'ffb060',.6)
    F=p.Y>=base; tile=((p.X-cx)/(1+(p.Y-base)/60)%18<1)|((p.Y-base)%11<1); p.a[F]=0; p.add(F*np.exp(-((p.X-cx)/(6+(p.Y-base)*.7))**2)*np.exp(-(p.Y-base)/70)*(1-.45*tile),'ff9a4a',.95); fig(p,'hero_valeria_veyr__counter__0.8',cx-4,382,.05,.35,.35,'ffb060','ffb060'); s=spr('hero_valeria_veyr__counter__0.8',down=True)[...,3]>0
    O=pixels(p,4,44); t=ui('n_tree',(396,1212,662,1452),dim=1.15)
    for i,x in enumerate((112,407,702)): paste(O,ui('n_tree',(396,1212,662,1452) if i!=1 else (396,1212,662,1452),dim=1.2),x,1652) if False else None
    t=ui('n_tree',(406,1219,642,1434)); u=ui('n_tree',(735,1219,971,1434))
    for im,x in((t,284),(u,560)): im=Image.fromarray(np.dstack([np.clip(np.array(im)[...,:3]*1.35,0,255),np.full((im.height,im.width),255)]).astype(np.uint8),'RGBA'); O.paste(rgb('040206'),(x-6,1726,x+242,1920)); paste(O,im,x,1732)
    say(O,'Something',96,34); say(O,'knocked.',96,1548,FIR); return O
def s5():
    p=Pic(270,480,'000000'); hz=236; sky(p,135,150,150,'2a1a4a',1.); b=ring(p,135,150,78,-.8,w=1.1,k=1.5,rays=1.3,spread=1.4); sk=p.Y>=hz; p.a[sk]=0; n=fbm(p.X,p.Y,6,30); p.add(sk*np.exp(-(np.hypot(p.X-135,(p.Y-292)*1.05)/84)**2)*(.35+n*.9),'a01c26',1.); rp=lambda i:round((1.5*np.sin(i*.9)+1.2*np.sin(i*.37))*min(1,(i-hz)/40)) if i>hz else 0
    m=fig(p,'enemy_syzareth__idle__0.4',135,hz+1,.16,.9,.9,'ff5a48','ff5a48',hot=1.3,down=True,rip=rp,own=.55); p.a[sk&(p.Y.astype(int)%7==0)]*=.72; p.add(np.exp(-((p.Y-hz)/.8)**2)*np.exp(-((p.X-135)/110)**2),'ffd0a0',1.)
    for q in range(26): g=np.random.default_rng(q); x,y=int(g.uniform(20,250)),int(g.uniform(hz+4,hz+140)); p.a[y,x:x+int(g.integers(3,12))]+=c3('ff7a5a')*.35
    fig(p,'hero_hellfire_samurai__idle__0.4',135,hz+1,.05,1.,.9); flare(p,*b,150); O=pixels(p,4,44); e=ui('n_deck',(362,1722,1080,1916)); paste(O,e,181,1660); say(O,'Who is',92,52); say(O,'looking back?',80,1490,BLO); return O
def feat():
    p=Pic(512,256); p.X=p.X-128; p.ox=128; cathedral(p); g=np.random.default_rng(5)
    for _ in range(90): x,y=int(g.uniform(0,512)),int(g.uniform(10,240)); p.a[y,x]=c3(['ffb060','e0561e','8f86ff'][int(g.integers(3))])
    p.a=p.a[:250]; O=pixels(p,2,48); t=P2.title('Blade',62,2,P2.IVO5,wid=5); paste(O,t,206-t.width/2,56); t=P2.title('Pulse',62,2,P2.IVO5,wid=5); paste(O,t,818-t.width/2,56); return O
J={'f':(feat,'feature/feature_1024x500'),'1':(s1,'screenshot/1_wait_for_it'),'2':(s2,'screenshot/2_take_one'),'3':(s3,'screenshot/3_count_the_eyes'),'4':(s4,'screenshot/4_something_knocked'),'5':(s5,'screenshot/5_who_is_looking_back')}
if __name__=='__main__':
    for k in sys.argv[2]: f,n=J[k]; o=f().convert('RGB'); o.save(f'{OUT}/{n}.png'); print('ok',n,o.size)
