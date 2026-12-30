"""Sunless Duel: five marks out of the name, fire on the left and violet on the right as in the feature."""
import sys
from logos5 import *
HOT=('3a0e10','8c2a18','d8662a','ffb45a','fff0cc'); ICE=('16122e','3a2f6e','6e62c0','b0a6ff','f2eeff'); STL=('1a1420','4a3e52','8a7c8e','cfc2c4','fff6ea')
def blade(p,x0,y0,x1,y1,w,curve,R,tip=.16,serr=0,line=True):
    """a blade from its guard to its point, one light half and one dark half"""
    L=np.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L; t=((p.X-x0)*ux+(p.Y-y0)*uy)/L; v=-(p.X-x0)*uy+(p.Y-y0)*ux-curve*4*np.clip(t,0,1)*(1-np.clip(t,0,1)); h=w*np.clip((1-t)/tip,0,1)**.6
    if serr: h=h*(1+.35*(np.abs(((t*serr)%1)-.5)*2-.5)*(v>0))
    m=(np.abs(v)<h)&(t>0)&(t<1); p.a[grow(m,2)]=c3('040206'); a=m&(v<0); b=m&(v>=0); p.cover(a*1.,R[3]); p.cover(b*1.,R[1]); p.cover((m&(v>h*.45))*1.,R[2]); p.cover((m&(v<-h*.55))*1.,R[4])
    if line: p.cover((m&(np.abs(v)<.8))*1.,R[0])
    return m
def along(x0,y0,x1,y1,P):
    L=np.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L; return [(x0+a*ux-b*uy,y0+a*uy+b*ux) for a,b in P]
def hilt(p,x0,y0,x1,y1,n,w,g,R,wrap):
    H=p.poly(along(x0,y0,x1,y1,[(0,-w),(0,w),(-n,w*.85),(-n,-w*.85)])); G=p.poly(smooth(along(x0,y0,x1,y1,[(5,-g),(6,0),(5,g),(-3,g*.92),(-3,0),(-3,-g*.92)]),6)); L=np.hypot(x1-x0,y1-y0); t=((p.X-x0)*(x1-x0)+(p.Y-y0)*(y1-y0))/L; v=(-(p.X-x0)*(y1-y0)+(p.Y-y0)*(x1-x0))/L
    p.a[grow((H>.5)|(G>.5),2)]=c3('040206'); p.cover(H,wrap); d=np.abs(((t/9)%1)-.5)*9+np.abs(v)*.9; p.cover((H>.5)*(d<2.6)*1.,R[3]); lit(p,G,R[2],R[4],R[3],k=.5)
def clash():
    p=Pic(256,256); sky(p,60,150,120,'5a1c10',.8); sky(p,200,120,130,'35206a',.95,9); ring(p,128,112,74,-1.57,w=1.3,k=1.35,rays=1.3,spread=1.5)
    B=(56,202,216,26); C=(202,206,34,34); blade(p,*C,12,-9,ICE,.22,7); hilt(p,*C,46,5.5,19,ICE,'2a1f4a'); blade(p,*B,8.5,-8,HOT); hilt(p,*B,52,5.5,17,HOT,'5a1418')
    x,y=126,120; g=np.random.default_rng(8); flare(p,x,y,120,k=.85)
    for _ in range(46):
        a=g.uniform(0,6.28); r=g.uniform(16,66); l=g.uniform(3,9); w=.8 if r>30 else 1.4; q=p.poly(along(x+np.cos(a)*r,y+np.sin(a)*r,x+np.cos(a)*(r+l),y+np.sin(a)*(r+l),[(0,-w),(l,0),(0,w)])); p.cover((q>.3)*1.,'ffe6a8' if r<34 else('ff9a4a' if np.cos(a)<0 else 'b0a6ff'))
    return p
def ess():
    p=Pic(256,256); sky(p,90,80,110,'5a1c10',.85); sky(p,170,180,120,'35206a',.95,9)
    for cx,cy,mid,R,sg in((126,82,np.deg2rad(205),HOT,1),(130,174,np.deg2rad(25),ICE,1)):
        dx,dy=p.X-cx,p.Y-cy; D=np.hypot(dx,dy); A=np.arctan2(dy,dx); q=np.abs((A-mid+np.pi)%(2*np.pi)-np.pi); half=np.deg2rad(131); th=23*np.clip(1-(q/half)**2.2,0,1)**.8; r0=56; m=(D<r0)&(D>r0-th)&(q<half); p.glow(m*1.,[R[2],R[1],R[1]],(3,10,26),(.55,.45,.4)); p.a[grow(m,2)]=c3('040206'); e=(r0-D)/np.maximum(th,1); p.cover(m*1.,R[2]); p.cover((m&(e<.45))*1.,R[3]); p.cover((m&(e<.18))*1.,R[4]); p.cover((m&(e>.78))*1.,R[1]); p.cover((m&(np.abs(e-.45)<.05))*1.,R[1])
        d=D<21; n=fbm(p.X,p.Y,int(cx),14); f=(D<21+7*n+2)&~d; p.glow(d*1.,[R[2],R[1]],(3,9),(.7,.5)); p.cover(f*1.,R[3]); p.cover(((D<24)&~d)*1.,R[4]); p.cover(d*1.,'020104')
    return p
def kabuto():
    p=Pic(256,256); sky(p,128,96,120,'3a1c4a',1.); b=ring(p,128,66,43,-1.0,w=1.2,k=1.4,rays=1.2,spread=1.6)
    def part(P,base,k=1.,o=2):
        m=p.poly(*[smooth(q) if s else q for q,s in P]); p.a[grow(m>.5,o)]=c3('040206'); M=m>.5; p.cover(m,base); ys,xs=np.where(M); u=np.clip((p.X-xs.min())/max(np.ptp(xs),1),0,1); w_=np.clip((p.Y-ys.min())/max(np.ptp(ys),1),0,1); d=np.clip(nd.distance_transform_edt(M)/9,0,1); sh=.42+.75*d*(1-.55*w_)+.25*(1-w_); sh=np.round(sh*5+(np.tile(B4,(64,64))-.5)*.7)/5; p.a[M]*=sh[M][:,None]; t=(1-d)*(1-w_*.5); p.add(M*t*np.clip(1-u*2.2,0,1),'ff8a3a',.55*k); p.add(M*t*np.clip(u*2.2-1.2,0,1),'7a6af0',.6*k)
        for q,g in((1,.95),(2,.35)): p.add((M&~shift(M,q,0)&(p.X<150))*1.,'ffc07a',g*k); p.add((M&~shift(M,-q,0)&(p.X>106))*1.,'a89cff',g*k); p.add((M&~shift(M,0,q))*1.,'fff0d8',g*k*.5)
        return M
    mir=lambda q:[q,[(256-x,y) for x,y in q]]
    for i,(w,y) in enumerate(((104,214),(97,198),(90,182),(82,166))):
        part([([(128-w,y),(128-w*.8,y-26),(128+w*.8,y-26),(128+w,y),(128+w*.93,y+8),(128-w*.93,y+8)],0)],'2a1218',.75)
        X=(p.X>128-w*.92)&(p.X<128+w*.92)&(np.abs(p.Y-y-1)<1.6)&(np.floor(p.X/5)%2==0); p.cover(X*1.,'b0402a')
    part([([(74,150),(80,222),(104,246),(128,252),(152,246),(176,222),(182,150)],0)],'120a10',.4)
    face=part([([(86,176),(92,214),(110,240),(128,246),(146,240),(164,214),(170,176),(150,186),(138,176),(128,196),(118,176),(106,186)],0)],'5a1a1c',.95)
    mo=p.poly([(102,218),(114,211),(128,214),(142,211),(154,218),(144,228),(128,231),(112,228)]); p.cover(mo,'0a0406'); T=(mo>.5)&(np.abs(((p.X-102)%9)-4.5)<3)&((p.Y<217)|(p.Y>226)); p.cover(T*1.,'e8c890')
    for s in(-1,1):
        for q in((26,196,42,204),(28,206,40,212)): p.cover(p.poly([(128+s*q[0],q[1]),(128+s*q[2],q[3]),(128+s*q[2],q[3]+2),(128+s*q[0],q[1]+3)]),'240a0c')
    part([([(58,150),(66,112),(92,86),(128,76),(164,86),(190,112),(198,150)],1)],'241a26',1.)
    for i in range(-3,4): x=128+i*19; q=p.poly([(128+i*7,80),(128+i*7+1.5,80),(x+i*3+1.2,146),(x+i*3-.6,146)]); p.cover((q>.4)*1.,'7a5a52' if i<=0 else '5a4e86')
    part([(q,1) for q in mir([(66,152),(34,128),(20,136),(26,158),(50,176),(70,172)])],'5a1a1c',1.)
    part([([(56,150),(92,140),(128,137),(164,140),(200,150),(188,166),(156,160),(128,166),(100,160),(68,166)],0)],'3a2420',1.1)
    for q in mir([(116,132),(92,122),(70,96),(60,58),(66,18),(72,10),(76,22),(78,56),(88,88),(104,106),(120,114)]): part([(q,1)],'c08030' if q[0][0]<128 else '7a68b8',1.1)
    part([([(116,140),(114,116),(128,106),(142,116),(140,140),(128,148)],1)],'b06a2a',1.)
    for s in(-1,1):
        e=p.poly([(128+s*15,184),(128+s*38,175),(128+s*36,183),(128+s*22,188)]); p.cover(grow(e>.4,2)*1.,'050204'); c='ff8a3a' if s<0 else 'a894ff'; p.glow(e,[c,c],(2,8),(1.,.6)); p.cover((e>.4)*1.,'fff4da')
    return p
def faces():
    p=Pic(256,256); p.a[:]=0; n=fbm(p.X,p.Y,5,60); b=np.exp(-((p.X-128)/70)**2); L=p.X<128; p.add(b*(.5+n)*L,'ff9a4a',.95); p.add(b*(.5+n)*~L,'8f7cff',.95)
    H=smooth([(-10,-10),(50,-10),(78,18),(88,48),(90,72),(88,84),(94,92),(113,122),(113,129),(100,134),(101,144),(106,150),(100,157),(103,163),(101,170),(98,178),(101,192),(94,206),(74,212),(56,216),(54,236),(60,266),(-10,266)],10)
    K=smooth([(266,-10),(206,-10),(206,14),(196,36),(178,50),(172,70),(154,80),(160,94),(150,110),(141,122),(146,132),(156,134),(150,144),(143,152),(154,158),(160,170),(148,178),(154,190),(143,206),(160,214),(188,214),(200,232),(196,266),(266,266)],10)
    h,k=p.poly(H),p.poly(K); hn=p.poly(smooth([(182,62),(166,50),(152,30),(147,6),(158,20),(176,30),(204,34)])); k=np.maximum(k,hn)
    for m in(h,k): p.cover(m,'050308')
    for m,s,c in((h>.5,-1,('fff0cc','ffb45a','c8541e','5a1c14')),(k>.5,1,('f2eeff','b0a6ff','5f50b0','281f52'))):
        for q,cc in zip((7,4,2,1),c[::-1]): p.a[m&~shift(m,s*q,0)&m]=c3(cc)
    for x,y,s in((78,98,-1),(174,98,1)):
        e=p.poly([(x-s*-9 if 0 else x-s*10,y-s*0-2),(x+s*8,y-5),(x+s*10,y+1),(x-s*4,y+4)]); c='ffb45a' if s<0 else 'ff3a3a'; p.glow(e,[c,c],(2,8),(.9,.5)); p.cover((e>.4)*1.,'fff4da')
    for y in(141,161,181): z=p.poly([(147,y+12),(158,y+9),(152,y+18)]) if 0 else None
    Q_=sword_poly(128,14,182,6.5,20,48); s=p.poly(*Q_); p.a[grow(s>.5,2)]=c3('040206'); bl=p.poly(Q_[0]); p.cover(bl*(p.X<128),'fff4da'); p.cover(bl*(p.X>=128),'b0a6ff'); hl=p.poly(*Q_[1:]); lit(p,hl,'6a4030',k=.8); fl=np.exp(-(np.hypot(p.X-128,(p.Y-96)/1.6)/16)**2); p.add(fl,'ffffff',.8); return p
def dee():
    p=Pic(256,256); sky(p,150,128,120,'4a1a30',.9); sky(p,220,140,90,'35206a',.8,9); cx,cy,r=92,122,98
    dx,dy=p.X-cx,p.Y-cy; D=np.hypot(dx,dy); A=np.arctan2(dy,dx); n=fbm(p.X,p.Y,4,26); right=p.X>92; q=np.abs(A)/(np.pi/2); th=34*np.clip(1-.62*q**2.4,.1,1); R0=r+10*(n-.45)*2*(1-q*.6)
    m=right&(D<R0)&(D>r-th); p.glow(m*1.,['ff9a4a','8c2a18','3a1c4a'],(4,14,34),(.5,.5,.5)); e=(D-(r-th))/np.maximum(th,1); up=np.clip(.5-dy/r*.5,0,1)
    for lo,hi,a,b in((-1,.22,'fff4da','f2eeff'),(.22,.48,'ffc46a','c0b6ff'),(.48,.74,'f07a2c','8a7ae0'),(.74,9,'a8341c','4a3c96')):
        z=m&(e>=lo)&(e<hi); t=(up+(np.tile(B4,(64,64))-.5)*.35)>.5; p.a[z&t]=c3(a); p.a[z&~t]=c3(b)
    p.a[right&(D<r-th)]=c3('030206'); s=2.6; blade(p,74,196,74,12,14,0,STL,.18); hilt(p,74,196,74,2,40,7,34,HOT,'5a1418'); g=(np.hypot(p.X-74,p.Y-195)<5)*1.; p.glow(g,['ff4a3a','8c1720'],(2,8),(.8,.5)); p.cover(g,'ff7a5a'); return p
R={'1':('1_hai_luoi_kiem',clash),'2':('2_chu_s_nhat_nguyet',ess),'3':('3_mu_giap_nhat_thuc',kabuto),'4':('4_doi_mat',faces),'5':('5_chu_d_kiem_mat_troi',dee)}
if __name__=='__main__': n,f=R[sys.argv[2]]; pixels(f(),2,32,dith=.04).save(f'{sys.argv[1]}/logo_{n}.png')
