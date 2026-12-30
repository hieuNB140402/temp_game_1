"""Two pictures that are two pictures. 1: from afar a skull, from near Aldric before two dead suns, his fallen and their mirror in the water. 2: a knight; turned upside down, a demon."""
import sys
from logo13 import *
import os
HERE=os.path.dirname(os.path.abspath(__file__))
def tree(m,x,y,a,l,w,g,d=0):
    if l<4 or d>7: return
    X,Y=x+np.cos(a)*l,y+np.sin(a)*l; m.line([(x*4,y*4),(X*4,Y*4)],fill=255,width=max(3,int(w*4)))
    for _ in range(2 if d<4 else 1): tree(m,X,Y,a+g.normal(0,.5)+g.choice([-.25,.25]),l*g.uniform(.68,.86),w*.68,g,d+1)
def field_skull():
    p=Pic(256,256); n=fbm(p.X,p.Y,6,40); n2=fbm(p.X*.45,p.Y*1.5,11,22); cx=128; X=np.abs(p.X-cx); L=p.X+(n-.5)*46+D4*30<cx; g=np.random.default_rng(5)
    grad(p,FULL,np.clip(.55-np.abs(p.Y-120)/330+(n-.5)*.5,0,.99),('05040a','0a0812','120c1c','1c1228'),1.)
    sk=[(128,12),(172,20),(208,54),(218,100),(208,132),(194,146),(190,166),(184,186),(178,206),(164,232),(146,244),(128,246)]; M=P(p,sk+[(256-x,y) for x,y in sk[-2:0:-1]],s=True); d=nd.distance_transform_edt(M); t=.98-np.exp(-d/9)*.62-np.clip((p.Y-120)/420,0,1)+(n2-.5)*.62-np.hypot(p.X-108,p.Y-56)/420
    grad(p,M&L,np.clip(t,0,.99),('3a1c1c','7a3c2a','b8744a','e2b07a','f6dcae','fff8e4'),1.); grad(p,M&~L,np.clip(t,0,.99),('241a3a','4a3a6e','7e6a9e','b4a2c6','dccfe2','fbf4ff'),1.)
    for x,y,r in((150,40,9),(108,30,6),(176,70,7),(84,60,5),(132,58,4),(190,100,5)): q=np.hypot(p.X-x,p.Y-y); m=(q<r)&M&((p.X-x)+(p.Y-y)<r*(.5+D4)); p.a[m]*=np.array([.93,.82,.72]) if x<cx else np.array([.82,.76,.92]); put(p,(np.abs(q-r)<.8)&(p.X+p.Y>x+y+r*.4)&M,'fff8e4')
    # storm clouds round the two suns: the sockets
    for s in(-1,1):
        q=P(p,[(cx+s*x,y) for x,y in((9,122),(14,100),(30,84),(56,78),(74,92),(74,118),(62,138),(38,144),(18,138))],s=True); e=nd.gaussian_filter(q.astype(np.float32),2.4)+(n-.5)*.5; w=e>.5; hot=s<0; SK=w if s<0 else SK|w; grad(p,w,np.clip(.95-(e-.5)*1.5+(n2-.5)*.6,0,.99),('0c0810','1c1018','3a1c1c','6a3426') if hot else('0a0812','161026','2c2048','54447a'),1.2); x0,y0=cx+s*43,112; D=sun(p,x0,y0,20,('8c2412','d04e18','f4882e','ffe0a0') if hot else('3a2a7a','6a54c8','a48cf0','ece2ff'),4+s,.8,N=54); put(p,(D<18)&(np.abs(n-.5)<.014),'8c2412' if hot else '4a3a9a')
    # dead trees lean in at the temples and the cheeks
    im=Image.new('L',(1024,1024)); dr=ImageDraw.Draw(im)
    for x,y,a,l,w in((20,176,-1.15,21,5.4),(8,150,-.75,19,4.4)):
        for s in(1,-1): tree(dr,x if s>0 else 256-x,y,a if s>0 else np.pi-a,l,w,np.random.default_rng(int(x+s)))
    T=(np.array(im.resize((256,256),Image.BOX))>120)&~SK; l,k=nd.label(T,np.ones((3,3))); T=np.isin(l,1+np.where(nd.sum(T,l,range(1,k+1))>40)[0]); put(p,T,INK); put(p,T&shift(~T,1,1)&~M,'3a2440'); 
    for i in range(7): x,y=g.uniform(30,226),g.uniform(16,66); w=g.uniform(3,6); put(p,P(p,[(x-w,y-w*.45),(x-w*.4,y-w*.5),(x,y),(x+w*.4,y-w*.5),(x+w,y-w*.45),(x+w*.35,y-w*.1),(x,y+w*.35),(x-w*.35,y-w*.1)]),INK)
    # broken walls make the cheek bones
    for s in(-1,1):
        w=P(p,[(cx+s*x,y) for x,y in((64,190),(64,170),(70,166),(70,156),(76,152),(78,160),(84,158),(84,146),(90,140),(96,148),(112,144),(128,150),(128,196))]); put(p,w,'08060c'); put(p,w&~shift(w,0,1),'8c4a2a' if s<0 else '5a4a8a')
        for i in range(3): x=cx+s*(84+i*14); q=P(p,[(x-2.6,176),(x-2.6,166),(x,161),(x+2.6,166),(x+2.6,176)]); put(p,q,'ffb45a' if s<0 else 'a48cf0')
    hy=180; put(p,(p.Y>hy-9*np.exp(-((p.X-cx)/22)**2))&(p.Y<hy+3)&(X<66),'0c080e')
    # Aldric himself, the cavity of the nose
    c=np.array(Image.open(HERE+'/cells/hero_aldric_veyr__idle__0.4.png').convert('RGBA')); l,k=nd.label(c[...,3]>0,np.ones((3,3))); z=nd.sum(c[...,3]>0,l,range(1,k+1)); q=l==1+int(np.argmax(z)); ys,xs=np.where(q); q=q[ys.min():ys.max()+1,xs.min():xs.max()+1]; v=c[ys.min():ys.max()+1,xs.min():xs.max()+1,:3].astype(np.float32)/255; h,w=q.shape; x0,y0=cx-w//2-1,hy-7-h; F=place(256,256,q,x0,y0); put(p,grow(F,3)&~grow(F,1),'fff8e4'); put(p,grow(F,1)&~F,INK); fl=np.zeros((256,256,3),np.float32); fl[y0:y0+h,x0:x0+w]=v; p.a[F]=np.clip(fl[F]**1.35*.8,0,1); put(p,F&~shift(F,1,0),'f0a050'); put(p,F&~shift(F,-1,0),'9a82e0')
    # the fallen: a row of pale shields, helms above; the water gives them back
    N=9
    for i in range(N):
        j=i-(N-1)/2; x=cx+j*13.2; yb=208-abs(j)**1.7*1.1; yt=yb-25+abs(j)*1.3; hot=j<=0
        hm=P(p,[(x-4.4,yt+3),(x-4.2,yt-5),(x-7,yt-11),(x-3,yt-8),(x,yt-9.5),(x+3,yt-8),(x+7,yt-11),(x+4.2,yt-5),(x+4.4,yt+3)]); put(p,grow(hm,1),INK); put(p,hm,'2a1c28' if hot else '221a3a'); put(p,hm&~shift(hm,1,1),'c8783c' if hot else '7a66b8'); put(p,(np.abs(p.X-x)<2.6)&(np.abs(p.Y-yt+3)<.7),'ffd890' if hot else 'd8c8ff')
        sh=P(p,[(x-6,yt),(x,yt-1.5),(x+6,yt),(x+6,yb-7),(x+3,yb-2),(x,yb),(x-3,yb-2),(x-6,yb-7)]); relief(p,sh,BO,4,.12,3+i,o=1,amb=.16,eng=((np.abs(p.X-x)<.7)|(np.abs(p.Y-(yt+9))<.7)).astype(np.float32)); 
        if i<N-1: xs_=x+6.6; put(p,(np.abs(p.X-xs_)<.7)&(p.Y>yt-24)&(p.Y<yb-3),INK); put(p,P(p,[(xs_-1.8,yt-23),(xs_,yt-30),(xs_+1.8,yt-23)]),INK)
    for i in range(N-1):
        j=i-(N-2)/2; x=cx+j*12.6; ya=212-abs(j)**1.7*1.0; yb=ya+19-abs(j)*1.4; sh=P(p,[(x-5.4,ya+5),(x-2.6,ya+1),(x,ya),(x+2.6,ya+1),(x+5.4,ya+5),(x+5.2,yb),(x-5.2,yb)]); sh=np.stack([np.roll(r,int(round(1.2*np.sin(k_*.9)))) for k_,r in enumerate(sh)]); relief(p,sh,BO,4,.1,30+i,o=1,dark=.06); put(p,sh&(p.Y.astype(int)%5==0),'8a6a5a' if j<0 else '7a6a9a')
    wl=M&(p.Y>224)&(p.Y.astype(int)%6==0)&(n>.46); put(p,wl,'fff8e4'); wl=M&(p.Y>222)&(p.Y.astype(int)%6==3)&(n<.5); put(p,wl,'5a3a4a')
    dust(p,40,9,('f4882e','a48cf0','fff8e4')); return p
def turn(q): return q[::-1,::-1]
def flip():
    p=Pic(256,256); c=128; n=fbm(p.X,p.Y,21,40); D=np.hypot(p.X-c,p.Y-c); A=np.arctan2(p.Y-c,p.X-c); up=p.Y+(n-.5)*30<c; t=np.clip(1.06-D/190+(n-.5)*.5-.1*np.abs(((A*20/np.pi)%2)-1),0,.99); grad(p,up,t,('0a060c','1c0a10','3e1016','7a2016','b8401a'),1.1); grad(p,~up,t,('08060e','100a1c','1e1238','38206a','5a34a0'),1.1)
    rr=np.random.default_rng(5).random(90); ti=(A/(2*np.pi)*90)%90; f=np.abs((ti%1)-.5)*2; Lr=(5+24*rr[np.floor(ti).astype(int)%90]**2)*(1-f)**.75; r=92; hot=p.Y<c
    for z,a,b in((1.,'8c2412','3c2690'),(.6,'e8641e','7a5ae0'),(.3,'ffc466','cdbcff')): m=(D>=r)&(D<r+3+Lr*z); put(p,m&hot,a); put(p,m&~hot,b)
    put(p,D<r+2.4,W); put(p,D<r,INK); put(p,(D<r-2)&(np.abs(fbm(p.X,p.Y,9,18)-.5)<.012),'2c1830')
    X=np.abs(p.X-c); sm=lambda q:[(256-x,y) for x,y in q]
    ribs_=lambda a,b,s:((np.abs(((np.hypot(X-a,p.Y-b)/s)%1)-.5)<.13)).astype(np.float32)
    # shoulders of the knight: horns of the demon
    sh=[(158,176),(182,176),(208,192),(226,220),(232,252),(214,232),(190,216),(160,212)]
    for q in(sm(sh),sh): relief(p,P(p,q,s=True),VI,9,.12,5,eng=ribs_(20,168,6.4),o=4,amb=.06)
    # horns of the knight: tusks of the demon
    ho=[(160,104),(180,100),(200,80),(206,48),(198,10),(222,44),(224,84),(200,116),(166,126)]
    for q in(sm(ho),ho): relief(p,P(p,q,s=True),BR if q is not ho else BR,8,.12,6,eng=ribs_(24,124,6.),o=4)
    hd=P(p,[(128,46),(152,50),(170,68),(178,98),(180,128),(176,162),(162,190),(144,206),(128,212),(112,206),(94,190),(80,162),(76,128),(78,98),(86,68),(104,50)],s=True); en=((np.abs(np.hypot(X-28,p.Y-168)-9)<.8)|(np.abs(np.hypot(X-28,p.Y-168)-4)<.8)|(np.abs(X-13-(p.Y-150)*.10)<.8)&(p.Y>148)|(np.abs(np.hypot(X,p.Y-128)-49)<.8)&(np.abs(p.Y-128)>20)).astype(np.float32); relief(p,hd,ST,16,.18,4,eng=en,o=4)
    # bronze: brow and nasal of the knight, brow and crest of the demon
    fr=P(p,[(76,104),(98,110),(120,120),(128,121),(136,120),(158,110),(180,104),(183,128),(180,152),(158,146),(142,138),(140,196),(128,214),(116,196),(114,138),(98,146),(76,152),(73,128)]); relief(p,fr,BR,6,.2,8,o=3)
    sl=P(p,[(125,140),(131,140),(132,186),(128,196),(124,186)]); put(p,grow(sl,1),BR[1]); put(p,sl,INK)
    for s in(-1,1):   # the eye is a wedge: it frowns whichever way it is held
        w=P(p,[(c+s*10,128),(c+s*44,113),(c+s*49,128),(c+s*44,143)]); put(p,grow(w,2),BR[1]); put(p,w,INK); e=P(p,[(c+s*17,128),(c+s*38,120),(c+s*41,128),(c+s*38,136)]); cc='ff8a3a' if s<0 else 'a088ff'; p.glow(e*1.,[cc,cc],(2,8),(.7,.45)); put(p,e,cc); put(p,P(p,[(c+s*22,128),(c+s*36,124),(c+s*38,128),(c+s*36,132)]),W)
        no=P(p,[(c+s*2,112),(c+s*9,116),(c+s*8,104),(c+s*3,100)]); put(p,grow(no,1),ST[2]); put(p,no,INK)
    # the crown of the knight: the mouth of the demon
    mo=P(p,[(88,92),(100,64),(128,56),(156,64),(168,92),(148,88),(128,86),(108,88)],s=True); put(p,grow(mo,3),ST[1]); put(p,mo,INK); put(p,mo&(p.Y>74)&(np.abs(n-.5)<.05),'5a1018')
    for i in range(9):
        j=i-4; x=c+j*8.7; b=88+abs(j)**1.6*.55; h=(22,15,14,14,13,14,14,15,22)[i]; relief(p,P(p,[(x-4.4,b+3),(x-3.2,b-h*.5),(x+j*.35,b-h),(x+3.2,b-h*.5),(x+4.4,b+3)]),BO,3,.08,3,o=2,amb=.14)
    for i in range(8):
        j=i-3.5; x=c+j*8.; b=57+abs(j)**1.7*.9; h=9; relief(p,P(p,[(x-3.4,b-3),(x-2.4,b+h*.5),(x,b+h),(x+2.4,b+h*.5),(x+3.4,b-3)]),BO,3,.08,3,o=2,amb=.05)
    bd=P(p,[(78,98),(90,92),(108,90),(128,89),(148,90),(166,92),(178,98),(179,106),(160,101),(128,97),(96,101),(77,106)]); relief(p,bd,BR,4,.15,3,o=2)
    for x,y in((92,97),(110,94),(128,93),(146,94),(164,97),(82,146),(174,146),(82,110),(174,110)): put(p,disc(p,x,y,2.6),INK); put(p,disc(p,x,y,1.8),BR[5])
    crack(p,hd&~fr&~mo,166,72,1.3,30,4,c='0c0c16',lit_=1); crack(p,hd&~fr,92,176,.9,30,6,c='0c0c16',lit_=1)
    flakes(p,30,lambda g,t:g.choice([20,236])+g.normal(0,14),lambda g,t:g.uniform(10,120),5,('d04e18','f4882e','ffc466'),2.6); flakes(p,30,lambda g,t:g.choice([20,236])+g.normal(0,14),lambda g,t:g.uniform(140,246),8,(VI[3],VI[4],VI[5]),2.6); return p
if __name__=='__main__': n,f={'1':('du_phong_1_hai_canh_mot_hinh',field_skull),'2':('du_phong_2_xoay_nguoc',flip)}[sys.argv[2]]; a=np.clip(f().a,0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/{n}.png')
