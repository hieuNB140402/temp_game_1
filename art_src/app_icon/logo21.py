"""Mark 23E as a katana with a long grip: round guard, wrapped grip with diamonds, curved body, temper line, the dead sun in the bare steel. 1: a span drawn, 2: more steel."""
import sys
from logo20 import *
def katana(bare,gu=12):
    p,n,f=base(); a=-.785; u,v0=ax(p,a,C-4,C+7); cv=lambda U:-.0010*(U-2)**2+1.5; v=v0-cv(u); g=np.random.default_rng(5); u0=gu-bare; mid=(gu-6+u0)/2+1; L=u<mid
    at=lambda U,V:(C-4+U*np.cos(a)-(V+cv(U))*np.sin(a),C+7+U*np.sin(a)+(V+cv(U))*np.cos(a))
    d=np.hypot(u-mid,v); dith(p,L,.58-d/95+(n-.5)*.35,('07060e','100c20','1e163c','32245e')); dith(p,~L,.58-d/95+(n-.5)*.35,('0c0508','1e0c0c','421610','702614'))
    w=np.where(u>gu+8,5+15*np.sin(np.clip((u-gu-8)/76,0,1)*np.pi)**.8,0)+(fbm(u*.45+90,v*.9+90,4,7)-.5)*28*np.clip((u-gu-10)/24,0,1); fl=(np.abs(v)<w)&(u>gu+9); dith(p,fl,.84-np.abs(v)/24-np.clip(u-62,0,99)/60+(f-.5)*.45,('2a0c0c','6a1c10','b83a16','f07a26','ffc060'))
    for _ in range(26): x,y=at(g.uniform(30,84),g.normal(0,17)); put(p,np.hypot(p.X-x,p.Y-y)<g.uniform(.5,1.2),('f07a26','ffc060')[int(g.integers(2))])
    # sheath
    end=-74; gone=np.clip((-u-44)/30,0,1); hw=7.; body=(np.abs(v)<hw)&(u<u0)&(u>end); sh=body&(n*.45+f*.55>gone*.62+.02); put(p,grow(sh,1)&~sh&(u<u0),'07060e'); dith(p,sh,.84-np.abs(v+3)/11+(f-.5)*.16,VIO)
    k=sh&(u<u0-13)&(u>u0-19); dith(p,k,.8-np.abs(v+2)/10,('0c0818','2c1e58','5a44a8')); 
    for i in range(3): z=np.abs(u-(u0-13.4-i*2.6)-v*.12)<.85; put(p,sh&z,'ddd0ff')
    for t_ in(0,1): U_=u-(u0-19-t_*2.5); z=(np.abs(U_+np.clip(v-6,0,9)*.5)<.9)&(v>5)&(v<13-t_*3); put(p,z,'b4a4f6')
    for _ in range(54):
        U=-g.uniform(42,88); x,y=at(U,g.normal(0,6+(-U-42)*.28)); q=g.uniform(.7,2.1); put(p,P(p,tr([(-q,0),(0,-q),(q,.2),(0,q)],x,y,1.,g.uniform(0,6))),VIO[2+int(g.integers(3))])
    # steel, its temper line and the sun
    b=(u>=u0)&(u<=gu)&(np.abs(v)<6.2); put(p,grow(b,1),'07060c'); p.glow(b*1.,['ffe8d0','c86a8a'],(3,13),(.75,.6)); put(p,b,'dcd6ea'); put(p,b&(v<-4),'a89cc4'); put(p,b&(np.abs(v+4)<.6),W); put(p,b&(v>1.6+1.1*np.sin(u*.75)+.6*np.sin(u*1.9)),W)
    s=5.6
    for h,c1,c2 in((u<mid,'7a64d8','b4a4f6'),(u>=mid,'f4802e','ffbe58')): rays(p,u-mid,v,s-.3,5,26,c1,3,b&h); put(p,(d<s)&h&b,c2)
    put(p,(d<s-1.3),'06050a')
    m=(np.abs(u-u0)<1.6)&(np.abs(v)<8.2); put(p,grow(m,1),'07060c'); dith(p,m,.92-np.abs(v+3)/12,('3a2468','7a64d8','cdbcff'))
    m=(u>gu-6)&(u<gu)&(np.abs(v)<6.6); dith(p,m,.95-np.abs(v+2)/10,GO); put(p,m&(u<gu-5),'5a3a14')
    # grip: ray skin in diamonds between the crossed cords
    e=gu+58; gr=(u>gu+3)&(u<e)&(np.abs(v)<5.9); put(p,grow(gr,1),'07060c'); T=8.; q=np.abs(((u-gu-3)/T)%1-.5)*T; dith(p,gr,.74-np.abs(v+2)/10+.0*q,('1c080e','4a1420','8a2430','cc4a42')); dm=gr&(q*1.35+np.abs(v)<4.4); put(p,gr&(q*1.35+np.abs(v)<5.6),'1c080e'); dith(p,dm,1.02-np.abs(v+1)/8,('b87a2a','f4c45a','fff0b8')); co=gr&(np.abs(np.abs(v)-q*1.45)<.5)&(q>2.6); put(p,co,'1c080e')
    m=((u>=e)&(u<e+5)&(np.abs(v)<6.4-np.clip(u-e-2,0,9)*.8)); put(p,grow(m,1),'07060c'); dith(p,m,.95-np.abs(v+2)/10,GO)
    # round guard, seen a little from the side
    E=np.hypot((u-gu-1)/4.6,v/16.5); m=E<1; put(p,grow(m,1),'07060c'); dith(p,m,.62-np.abs(v+5)/34+(u-gu)*-.03,('2a1a12','5a3a14','b87a2a','f4c45a')); put(p,m&(E>.80),'f4c45a'); put(p,m&(E>.80)&(v>4),'b87a2a'); put(p,m&(E>.80)&(v<-7),'fff0b8')
    for z in(-10.5,10.5): put(p,np.hypot((u-gu-1)/1.9,(v-z)/2.6)<1,'07060c')
    m=(u>gu+1)&(u<gu+5)&(np.abs(v)<6.4); put(p,m,'5a3a14'); dith(p,m&(u>gu+2),.95-np.abs(v+2)/10,GO); return p
R={'1':('23k1_katana_rut_mot_gang',lambda:katana(31,13)),'2':('23k2_katana_rut_nua_chung',lambda:katana(47,17))}
if __name__=='__main__': n,f=R[sys.argv[2]]; a=np.clip(f().a[:M,:M],0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/logo_{n}.png')
