"""The game in a few flat shapes: horns, a scythe, a blade, a dead sun, one point of light. Fire against violet."""
import sys,os
from logos5 import *
INK='08050c'; F0,F1,F2,F3='4a140f','a8341a','ee7a2c','ffd08a'; I0,I1,I2,I3='1c1440','43309a','8a72ec','d8ccff'; W='fff8e6'
D4=(np.tile(B4,(64,64))-.5)
def put(p,m,c): p.a[m]=c3(c)
def P(p,*q,s=False,n=12): return p.poly(*[smooth(x,n) if s else x for x in q])>.5
def grad(p,m,t,cols,d=.9):
    """flat bands of colour that run into each other by dither only"""
    i=np.clip(np.floor(t*len(cols)+D4*d),0,len(cols)-1).astype(int); L=np.stack([c3(c) for c in cols]); p.a[m]=L[i][m]
def disc(p,x,y,r): return np.hypot(p.X-x,p.Y-y)<r
def spark(p,x,y,r,c=W):
    a,b=np.abs(p.X-x),np.abs(p.Y-y); put(p,(a**.55+b**.55)<r**.55,c)
def katana(x0,y0,x1,y1,w,c,n=40):
    L=np.hypot(x1-x0,y1-y0); u=((x1-x0)/L,(y1-y0)/L); v=(-u[1],u[0]); A,B=[],[]
    for i in range(n+1):
        t=i/n; b=c*4*t*(1-t); h=w*min(1,(1-t)/.14)**.7; A.append((x0+u[0]*t*L+v[0]*(b-h),y0+u[1]*t*L+v[1]*(b-h))); B.append((x0+u[0]*t*L+v[0]*(b+h),y0+u[1]*t*L+v[1]*(b+h)))
    return A+B[::-1]
# 1 a dead sun that wears horns: the mask of the hero and the face of the demon at once
def horns():
    p=Pic(256,256); T=np.ones((256,256),bool); D=np.hypot(p.X-128,p.Y-146); grad(p,T,np.clip(1.25-D/150,0,.99),[INK,'160c22','2a1238','4a1840'])
    for R,c in((92,F1),(84,F2),(78,F3)): m=disc(p,128,146,R); put(p,m&(p.X<128),c); put(p,m&(p.X>=128),{F1:I1,F2:I2,F3:I3}[c])
    put(p,disc(p,128,146,73),INK); H=[(120,98),(82,100),(44,78),(26,38),(38,8),(44,40),(66,66),(100,76),(122,84)]
    a=P(p,H,s=True); b=a[:,::-1]; 
    for m,c0,c1,c2 in((a,F1,F2,F3),(b,I1,I2,I3)): put(p,grow(m,4),INK); put(p,m,c1); put(p,m&~shift(m,0,5),c2); put(p,m&~shift(m,0,-5),c0)
    j=P(p,[(128,68),(140,88),(128,112),(116,88)]); put(p,grow(j,3),INK); put(p,j,W)
    for s,c in((-1,F3),(1,I3)):
        e=P(p,[(128+s*10,158),(128+s*50,138),(128+s*44,156),(128+s*26,163)]); put(p,e,c); put(p,e&shift(e,0,5),W)
    return p
# 2 the parry: something enormous stopped by one thin line
def stop():
    p=Pic(256,256); T=np.ones((256,256),bool); t=np.clip((p.X*.8+p.Y*-.6+90)/330,0,.99); grad(p,T,t,[F0,'3a1428','2a1440',I0,'120c28'],1.4)
    c=disc(p,150,92,150)&~disc(p,112,64,142)&(p.Y>-1); c=disc(p,128,72,132)&~disc(p,112,38,124); put(p,grow(c,3),INK); e=np.hypot(p.X-112,p.Y-38)-124; w=np.maximum(e,0); put(p,c,I1); put(p,c&(w<26),I2); put(p,c&(w<9),I3)
    x,y=118,171; b=P(p,katana(28,250,x+2,y-4,6.5,-6)); put(p,grow(b,3),INK); put(p,b,F2); put(p,b&shift(b,3,3),F3); put(p,b&~shift(b,-2,-2),W)
    D=np.hypot(p.X-x,p.Y-y)
    for R,cc in((44,F2),(27,F3)): m=(np.abs(D-R)<1.6)&(np.abs(((np.arctan2(p.Y-y,p.X-x)*6/np.pi)%1)-.5)<.34); put(p,m,cc)
    q=disc(p,x,y,13); put(p,grow(q,2),INK); put(p,q,W); spark(p,x,y,62); return p
# 3 the cut picture: a horned head above, a blade below, nothing more
def cut():
    p=Pic(256,256); k=(p.Y-236)+p.X*.86; up=k<0; grad(p,up,np.clip(1.05-np.hypot(p.X-96,p.Y-70)/190,0,.99),[I0,'2a1c68',I1,'5a44c0']); grad(p,~up,np.clip(1.1-np.hypot(p.X-176,p.Y-186)/170,0,.99),[F0,'7a2414',F1,'d85e22'])
    M=lambda q:[(184-x,y) for x,y in q]; h=[(74,88),(44,86),(14,60),(6,14),(14,-8),(24,30),(46,56),(84,66)]; HN=(P(p,h,s=True)|P(p,M(h),s=True))&up; hd=P(p,[(62,72),(92,62),(122,72),(136,96),(130,122),(118,132),(114,164),(92,186),(70,164),(66,132),(54,122),(48,96)])&up; H=HN|hd; put(p,grow(H,3)&up,I2); put(p,H,INK); put(p,HN&~shift(HN,3,4),I1); put(p,HN&~shift(HN,2,2),I3)
    for sx in(-1,1):
        e=P(p,[(92+sx*8,112),(92+sx*36,96),(92+sx*32,110),(92+sx*18,117)])&up; put(p,e,'ff4a3a'); put(p,e&shift(e,0,5),'ffc0a0')
    for i in range(-3,4): t=P(p,[(92+i*7-3,136+abs(i)),(92+i*7+3,136+abs(i)),(92+i*7,146+abs(i)*.5)])&up; put(p,t,I3)
    n=P(p,[(92,120),(97,129),(87,129)])&up; put(p,n,I1)
    b=P(p,katana(120,246,240,92,10,7))&~up; put(p,grow(b,4)&~up,INK); put(p,b,F3); put(p,b&shift(b,5,4),F2); put(p,b&~shift(b,3,2),W)
    g=P(p,along2(120,246,240,92,[(2,-24),(6,0),(2,24),(-7,22),(-3,0),(-7,-22)]))&~up; put(p,grow(g,3),INK); put(p,g,INK); put(p,g&~shift(g,2,2),F3)
    d=np.abs(k)/1.32; w=5*np.clip(1-np.abs(p.X-140)/170,0,1); put(p,d<w+4,INK); put(p,d<w,W); return p
def along2(x0,y0,x1,y1,Q_):
    L=np.hypot(x1-x0,y1-y0); a,b=(x1-x0)/L,(y1-y0)/L; return [(x0+u*a-v*b,y0+u*b+v*a) for u,v in Q_]
# 4 the giant whose head is the eclipse, and the one who came for it
def giant():
    p=Pic(256,256); T=np.ones((256,256),bool); D=np.hypot(p.X-128,p.Y-84); grad(p,T,np.clip(1.2-D/175,0,.99),['1a0a14',F0,'7a2016',F1,'d85e22',F2],1.1)
    w=[(118,132),(104,96),(84,60),(54,28),(14,8),(18,14),(2,60),(4,112),(12,98),(24,92),(26,124),(28,150),(38,130),(52,124),(58,150),(64,172),(74,150),(90,144),(106,160)]
    for q in(w,[(256-x,y) for x,y in w]):
        m=P(p,q); put(p,m,INK)
        for t in((6,104),(28,142),(64,164)): x0,y0=(84,60) ; f=P(p,[(84,59),(87,63),(t[0]+1,t[1]),(t[0]-1,t[1])]) ; f=f if q is w else f[:,::-1]; put(p,f&m,F0)
    b=P(p,[(128,112),(152,120),(166,138),(158,168),(148,196),(156,256),(100,256),(108,196),(98,168),(90,138),(104,120)],s=True); put(p,b,INK); r=disc(p,128,78,43); put(p,grow(r,3),INK); put(p,r,F3); put(p,disc(p,128,78,39),W); put(p,disc(p,128,79,35),INK)
    for s in(-1,1): e=P(p,[(128+s*5,87),(128+s*22,77),(128+s*19,87),(128+s*11,91)]); put(p,e,'ff5a2a')
    c=disc(p,128,142,11); put(p,c,F2); put(p,disc(p,128,142,6),INK)
    g=p.Y>232; put(p,g,INK); put(p,(p.Y>230)&(p.Y<=232)&(np.abs(p.X-128)<96),F2); z=(p.Y>150)&(p.Y<232)&(np.abs(p.X-128)<8+(p.Y-150)*.35); 
    c=np.array(Image.open(os.path.dirname(os.path.abspath(__file__))+'/cells/hero_hellfire_samurai__skill_pyre__0.15.png').convert('RGBA')); l,k=nd.label(c[...,3]>0,np.ones((3,3))); z=nd.sum(c[...,3]>0,l,range(1,k+1)); q=l==1+int(np.argmax(z)); ys,xs=np.where(q); q=q[ys.min():ys.max()+1,xs.min():xs.max()+1]; v=c[ys.min():ys.max()+1,xs.min():xs.max()+1,:3].astype(float); Y=np.arange(q.shape[0])[:,None]; X=np.arange(q.shape[1])[None]
    x0=128-q.shape[1]//2+2; y0=232-q.shape[0]; F=lambda m:place(256,256,m,x0,y0); lum=v.max(-1); hot=q&(X>q.shape[1]*.55)&(Y<26)&(lum>150)&(v[...,0]>v[...,2]*1.25); m=F(q); put(p,grow(m,3),INK); put(p,m,I1); put(p,F(q&(lum>95)),I2); put(p,F(q&(lum>185)),I3); put(p,m&~shift(m,1,0),I3); put(p,F(hot),W); return p
# 5 one circle, two wills, a blade between them
def circle():
    p=Pic(256,256); T=np.ones((256,256),bool); grad(p,T,np.clip(.95-np.hypot(p.X-128,p.Y-128)/210,0,.99),[INK,'140c22','22123a']); R=104; C=disc(p,128,128,R); th=np.deg2rad(-38); u=(p.X-128)*np.cos(th)+(p.Y-128)*np.sin(th); v=-(p.X-128)*np.sin(th)+(p.Y-128)*np.cos(th); cv=26*np.sin(np.pi*u/R); A=C&(v<cv); B=C&(v>=cv)
    put(p,disc(p,128,128,R+7),W); put(p,disc(p,128,128,R+3),INK); r=np.hypot(p.X-128,p.Y-128)/R; grad(p,A,np.clip(1.02-r*.55-v/R*.0,0,.99),[I0,I1,I2],1.); grad(p,B,np.clip(1.02-r*.55,0,.99),[F0,F1,F2],1.)
    n=np.abs(v-cv); L=R+34; hh=9*np.clip((L-np.abs(u))/40,0,1)**.8; bl=(n<hh)&(u>-62); cv2=v-cv; put(p,(n<hh+4)&(u>-62)&(u<L),INK); put(p,bl&(cv2<0),I3); put(p,bl&(cv2>=0),W); put(p,bl&(np.abs(cv2)<1),I1)
    x=lambda a,b:(128+a*np.cos(th)-b*np.sin(th),128+a*np.sin(th)+b*np.cos(th)); y0=26*np.sin(np.pi*-62/R); g=P(p,[x(-58,y0-26),x(-54,y0),x(-58,y0+26),x(-68,y0+24),x(-65,y0),x(-68,y0-24)]); h=P(p,[x(-64,y0-5),x(-64,y0+5),x(-118,y0+16),x(-118,y0+5)]); put(p,grow(g|h,4),INK); put(p,h,F1); put(p,h&(np.floor(u/6)%2==0),F3); put(p,g,F2); put(p,g&~shift(g,-3,2),F3)
    e=P(p,[x(-34,-58),x(4,-66),x(26,-46),x(-6,-48)]); put(p,grow(e,3),INK); put(p,e,'ff4a3a'); put(p,disc(p,*x(-2,-55),3.6),W); q=disc(p,*x(22,56),19); put(p,disc(p,*x(22,56),23),F3); put(p,q,INK); return p
R={'1':('1_mat_troi_co_sung',horns),'2':('2_mot_duong_chan_lai',stop),'3':('3_nhat_cat',cut),'4':('4_ke_mang_nhat_thuc',giant),'5':('5_mot_vong_hai_y_chi',circle)}
if __name__=='__main__': n,f=R[sys.argv[2]]; a=np.clip(f().a,0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/logo_{n}.png')
