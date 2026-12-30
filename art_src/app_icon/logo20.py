"""Mark 23E with the whole sword in the picture: pommel, wrapped grip, guard, bare steel with the dead sun, sheath that falls to ash. 1: drawn a span, 2: half drawn."""
import sys
from logo19 import *
VIO=('0c0818','2c1e58','5a44a8','9c86ea','ddd0ff'); FIR=('4a120c','a82a14','ec6a22','ffbe58','fff0c0')
def sword(bare):
    p,n,f=base(); a=-.785; u,v=ax(p,a); g=np.random.default_rng(5); u0=22-bare; mid=(22+u0)/2; L=u<mid
    at=lambda U,V:(C+U*np.cos(a)-V*np.sin(a),C+U*np.sin(a)+V*np.cos(a))
    d=np.hypot(u-mid,v); dith(p,L,.60-d/95+(n-.5)*.35,('07060e','100c20','1e163c','32245e')); dith(p,~L,.60-d/95+(n-.5)*.35,('0c0508','1e0c0c','421610','702614'))
    # fire streams off the hilt, behind it
    w=np.where(u>22,6+15*np.sin(np.clip((u-22)/62,0,1)*np.pi)**.8,0)+(fbm(u*.45+90,v*.9+90,4,7)-.5)*26*np.clip((u-24)/24,0,1); fl=(np.abs(v)<w)&(u>24); dith(p,fl,.92-np.abs(v)/24-np.clip(u-58,0,99)/60+(f-.5)*.45,('2a0c0c','6a1c10','b83a16','f07a26','ffc060'))
    for _ in range(26): x,y=at(g.uniform(34,84),g.normal(0,17)); put(p,np.hypot(p.X-x,p.Y-y)<g.uniform(.5,1.2),('f07a26','ffc060')[int(g.integers(2))])
    # sheath: whole at the mouth, ash at the foot
    end=-70; gone=np.clip((-u-34)/(-end-34),0,1); hw=9.2-np.clip(-u-10,0,99)*.03; tip=np.clip((u-end)/7,0,1)**.5; body=(np.abs(v)<hw*tip)&(u<u0)&(u>end); sh=body&(n*.45+f*.55>gone*.62+.02)
    put(p,grow(sh,1)&~sh&(u<u0),'07060e'); dith(p,sh,.84-np.abs(v+4)/14+(f-.5)*.2,VIO)
    for x in(u0-9,u0-24): put(p,sh&(np.abs(u-x)<2.2),'ddd0ff'); put(p,sh&(np.abs(u-x)<1.2),'7a64d8'); put(p,sh&(np.abs(np.abs(u-x)-2.6)<.6),'0c0818')
    put(p,sh&(np.abs(v)<.8)&(u<u0-28)&(u>u0-44),'ddd0ff')
    for _ in range(54):
        U=-g.uniform(36,86); x,y=at(U,g.normal(0,7+(-U-36)*.26)); q=g.uniform(.7,2.1); put(p,P(p,tr([(-q,0),(0,-q),(q,.2),(0,q)],x,y,1.,g.uniform(0,6))),VIO[2+int(g.integers(3))])
    # steel
    b=(u>=u0)&(u<=22)&(np.abs(v)<7.6); put(p,grow(b,1),'07060c'); p.glow(b*1.,['ffe8d0','c86a8a'],(3,11),(.55,.4)); put(p,b,W); put(p,b&(v>3.6),'cfc2dc'); put(p,b&(np.abs(v-3.6)<.6),'9a8cb4')
    for s,c1,c2 in((u<mid,'7a64d8','b4a4f6'),(u>=mid,'f4802e','ffbe58')): rays(p,u-mid,v,6.4,5.5,28,c1,3,b&s); put(p,(d<7)&s,c2)
    put(p,d<5.7,'06050a')
    # mouth of the sheath, guard, grip, pommel
    def bar(x,q,h,cols): m=(np.abs(u-x)<q)&(np.abs(v)<h-np.abs(u-x)*.6); put(p,grow(m,1),'07060c'); dith(p,m,.92-np.abs(v+h*.3)/(h*1.5),cols)
    bar(u0,2.2,11.5,('3a2468','7a64d8','cdbcff'))
    gr=(u>25)&(u<56)&(np.abs(v)<5.2+.5*np.abs(((u-25)/7.75)%1-.5)); put(p,grow(gr,1),'07060c'); dith(p,gr,.8-np.abs(v+2)/8,('1a0a10','3c1420','6a2230','98383c')); dm=gr&(np.abs(((u-25)/7.75)%1-.5)*7.75*1.35+np.abs(v)<4.6); dith(p,dm,.95-np.abs(v+1)/8,GO)
    bar(24,2.8,20,GO); 
    for s in(-1,1): m=np.hypot(u-24,v-s*20)<3; put(p,grow(m,1),'07060c'); dith(p,m,.95-np.hypot(u-24+1,v-s*20+1)/5,GO)
    m=np.hypot(u-59,v)<6; put(p,grow(m,1),'07060c'); dith(p,m,1.-np.hypot(u-58,v+2)/9,GO); put(p,np.hypot(u-59,v)<2.6,'c8281c'); put(p,np.hypot(u-58.4,v+.8)<1,'ffb08a')
    return p
R={'1':('23e1_rut_mot_gang',lambda:sword(26)),'2':('23e2_rut_nua_chung',lambda:sword(44))}
if __name__=='__main__': n,f=R[sys.argv[2]]; a=np.clip(f().a[:M,:M],0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/logo_{n}.png')
