"""Mark 23 (a blade drawn by a finger's width, the dead sun in its steel) in six manners. 128 cells a side."""
import sys
from logo18 import *
GO=('5a3a14','b87a2a','f4c45a','fff0b8')
def ax(p,a,cx=C,cy=C): c,s=np.cos(a),np.sin(a); return (p.X-cx)*c+(p.Y-cy)*s,-(p.X-cx)*s+(p.Y-cy)*c
def rays(p,u,v,r,l,K,c,seed=3,clip=None):
    D=np.hypot(u,v); A=np.arctan2(v,u)/(2*np.pi)+.5; q=np.random.default_rng(seed).random(K)[np.floor(A*K).astype(int)%K]; f=1-np.abs(((A*K)%1)-.5)*2; m=(D>=r)&(D<r+l*(.25+q)*f); put(p,m if clip is None else m&clip,c); return D
# a: a poster of four flat bands
def poster():
    p,n,f=base(); u,v=ax(p,-np.pi/4); put(p,FULL,'c4201c'); put(p,(v<-30)&(D4<np.clip((-v-30)/50,0,1)),'a01418'); put(p,(v>30)&(D4<np.clip((v-30)/50,0,1)),'7a0c14'); b=np.abs(v)<25; put(p,(np.abs(v)<29)&(np.abs(v)>=25)&(np.abs(u+1)>28),'0c070a'); put(p,b,'0c070a'); k=b&(np.abs(u+1)<25); put(p,k,'fbf3e2'); put(p,k&(v>13),'d8c8b8'); 
    for x in(-28,26): put(p,(np.abs(v)<33)&(np.abs(u-x)<3),'f0b440')
    for i in range(6): d=np.abs(u-41-i*17)+np.abs(v)*.85; put(p,d<11,'f0b440'); put(p,d<6.5,'0c070a')
    for i in range(5): put(p,b&(np.abs(u+44+i*13)<1.2),'c4201c')
    D=np.hypot(u+1,v); rays(p,u+1,v,14,8,24,'f07a24',5,k); put(p,D<16.5,'f0b440'); put(p,D<14.5,'0c070a'); return p
# b: nothing but the gap
def gap():
    p,n,f=base(); u,v=ax(p,-.62); put(p,FULL,'050408'); w=np.clip(1-np.abs(v)/84,0,1); s=np.abs(u)<17; be=(np.abs(u)<17+np.abs(v)*.10)&(np.abs(v)>=17); dith(p,be,w**2.2*.95+(n-.5)*.3,('050408','1c0a12','5a1a14','b8481a','f8a848')); put(p,s&(np.abs(v)<17),W); dith(p,s&(np.abs(v)<17),.98-np.abs(v+5)/30+(f-.5)*.1,('8a7a90','d8cce0','ffffff'))
    D=rays(p,u,v,11.5,7,40,'f4802e',3,s&(np.abs(v)<17)); put(p,D<13.2,'ffd890'); put(p,D<11.6,'050408')
    for e in(-17,17): L=np.abs(u-e)<.9; put(p,L&(np.abs(v)<20),'fff0c0')
    for z in(-17,17):
        L=(np.abs(v-z)<.8)&(np.abs(u)>19); put(p,L&(D4<np.clip(1.15-np.abs(u)/66,0,1)),'8a4a2a' if z<0 else '3a1c24')
    for i in range(4): d=np.abs(u-30-i*13)+np.abs(v); L=np.abs(d-7.5)<.9; put(p,L&(D4<1.1-i*.26),'8a4a2a')
    return p
# c: the guard is the sun
def guard():
    p,n,f=base(); X=p.X-C; Y=p.Y; dith(p,FULL,.62-np.hypot(X,Y-60)/110+(n-.5)*.35,('07060c','0e0a16','1a1024','2a1832')); D=np.hypot(X,Y-60); A=np.arctan2(Y-60,X); g=np.random.default_rng(6); K=72; q=g.random(K)[np.floor((A/(2*np.pi)+.5)*K).astype(int)%K]; fz=1-np.abs((((A/(2*np.pi)+.5)*K)%1)-.5)*2
    s=(np.abs(X)<8)&(Y>60); dith(p,s,.8-np.abs(X+3)/9-(Y-60)/200,('12080e','2c1420','54243a','8a3a50')); put(p,s&(np.abs((Y/7)%1-.5)<.09),'12080e')
    h=(np.abs(X)<7)&(Y<60); dith(p,h,.85-np.abs(X+3)/9,('140e18','2c2032','4e3c54','7c6480')); di=h&((np.abs(((Y-3)/12)%1-.5)*12*1.2+np.abs(X))<6.4); dith(p,di,.85-np.abs(X+2)/9,GO)
    for r,c in((1.,'7a2414'),(.62,'f07a24'),(.32,'ffd890')): put(p,(D>=36)&(D<37+(4+15*q**2)*fz*r),c)
    put(p,D<37,'fff4dc'); put(p,D<35,'06050a'); put(p,(np.abs(D-29)<.6),'3a1c24')
    for i in range(8): a=i*np.pi/4+np.pi/8; put(p,np.hypot(X-np.cos(a)*29,Y-60-np.sin(a)*29)<2.2,'06050a'); put(p,np.hypot(X-np.cos(a)*29,Y-60-np.sin(a)*29)<1.5,'b87a2a')
    m=(np.abs(X)<6.5)&(np.abs(Y-60)<17); w=P(p,[(C-7,60),(C,41),(C+7,60),(C,79)]); p.glow(w*1.,['ffffff','f07a24'],(2,8),(.4,.4)); put(p,w,'fffbea'); put(p,w&(X>.5),'c8b8d0'); return p
# d: ink
def inked():
    p,n,f=base(); u,v=ax(p,-.62); dith(p,FULL,.95-np.hypot(p.X-60,p.Y-60)/190+(n-.5)*.4,('b0a288','cfc3aa','e4dac4','f2ead8')); br=fbm(u*.16+80,v*1.1+80,5,3); sh=(np.abs(v+(n-.5)*7)<14.5)&(u<-19+(f-.5)*3); dry=br>.50+np.clip((u+64)/52,0,1)*.36; put(p,sh&~dry,'0e0b0e'); hd=(np.abs(v+(n-.5)*7)<13)&(u>22+(f-.5)*3); dry=br>.52+np.clip((66-u)/52,0,1)*.36; put(p,hd&~dry,'0e0b0e')
    for i in range(3): d=np.abs(u-34-i*13)+np.abs(v)*1.1; put(p,d<5+(f-.5)*2,'f2ead8')
    t=(np.abs(u-20+(f-.5)*2)<2.6)&(np.abs(v)<27+(n-.5)*8); put(p,t,'0e0b0e'); t=(np.abs(u+18)<1.6)&(np.abs(v)<18); put(p,t,'0e0b0e')
    for z in(-12,12): put(p,(np.abs(v-z+(f-.5)*2)<.8)&(np.abs(u)<18)&(br<.62),'0e0b0e')
    D=np.hypot(u,v); rays(p,u,v,9,8,22,'b8161a',7); put(p,D<11+(f-.5)*2.4,'b8161a'); put(p,(D<11)&(v<-2)&(D4<.35),'e0382c'); put(p,D<8+(f-.5)*2,'0e0b0e'); g=np.random.default_rng(9)
    for _ in range(16): x,y=C+g.normal(0,26),C+g.normal(0,26); 
    for x,y,q in((52,96,2.6),(47,105,1.5),(57,103,1.),(84,30,1.6),(24,58,1.4),(100,88,1.2),(18,66,.9)): put(p,np.hypot(p.X-x,p.Y-y)<q,'b8161a' if y>90 and x<60 else '0e0b0e')
    return p
# e: the sheath is ash, the hilt is fire
def two():
    p,n,f=base(); u,v=ax(p,-.62); L=u<0; dith(p,L,.62-np.hypot(u,v)/110+(n-.5)*.4,('07060e','120d22','221640','382468')); dith(p,~L,.62-np.hypot(u,v)/110+(n-.5)*.4,('0c0508','220c0c','481610','7c2814'))
    gone=np.clip((-u-24)/50,0,1); sh=(np.abs(v)<17)&(u<-20)&(n*.5+f*.5>gone*.75+.06); dith(p,sh,.8-np.abs(v+7)/26+(f-.5)*.3,('0c0818','2c1e58','5a44a8','9c86ea','ddd0ff')); put(p,sh&(np.abs((u/9)%1-.5)<.07),'0c0818')
    g=np.random.default_rng(5); a=-.62
    for _ in range(46): U=-g.uniform(34,86); V=g.normal(0,13+(-U-30)*.18); x,y=C+U*np.cos(a)-V*np.sin(a),C+U*np.sin(a)+V*np.cos(a); w=g.uniform(.8,2.2); put(p,P(p,tr([(-w,0),(0,-w),(w,.2),(0,w)],x,y,1.,g.uniform(0,6))),('5a44a8','9c86ea','ddd0ff')[int(g.integers(3))])
    fl=(np.abs(v)<15+np.clip(u-26,0,99)*.12+(fbm(u*.5+90,v+90,4,8)-.5)*np.clip(u-24,0,40)*1.1)&(u>24); dith(p,fl,.98-np.abs(v)/26+(f-.5)*.4-np.clip(u-50,0,99)/90,('4a120c','a82a14','ec6a22','ffbe58','fff0c0'))
    for x,q,h in((-20,2.4,20),(24,3.8,31)): g_=(np.abs(u-x)<q)&(np.abs(v)<h-np.abs(u-x)); put(p,grow(g_,1),'07060c'); dith(p,g_,.85-np.abs(v+8)/38,('3a2468','7a64d8','cdbcff') if x<0 else GO)
    b=(u>-17.6)&(u<20.2)&(np.abs(v)<14); p.glow(b*1.,['ffe0c0','c86a8a'],(3,12),(.4,.35)); put(p,b,W); put(p,b&(v>9),'d8cce0'); D=np.hypot(u-1,v); rays(p,u-1,v,10,7,36,'f4802e',3,b&(u>1)); rays(p,u-1,v,10,7,36,'7a64d8',3,b&(u<=1)); put(p,(D<11.6)&(u>1),'ffbe58'); put(p,(D<11.6)&(u<=1),'b4a4f6'); put(p,D<10,'06050a'); return p
# f: the sword is bent into the rim of the sun; the bare steel is the last bead of light
def ring():
    p,n,f=base(); X=p.X-C; Y=p.Y-C; D=np.hypot(X,Y); A=np.arctan2(Y,X); dith(p,FULL,.5-np.abs(D-40)/60+(n-.5)*.35,('050408','0c0810','180c16','2a1018')); T=((A+np.pi/4+np.pi)%(2*np.pi))-np.pi; fz=fbm(A*9+60,D*.2+60,4,3); put(p,(D<37)&(D>=25)&(D4<np.clip((D-27)/9,0,1)*.75*(.4+fz)),'6a2414'); put(p,(D<33)&(D>=28)&(D4<np.clip((D-28)/5,0,1)*fz*.9),'b8481a'); put(p,D<28,'020204'); s=np.where(T*40>112,T*40-80*np.pi,T*40)   # s runs along the rim, 0 at the upper right
    w=9.5; sh=(np.abs(D-40)<w*np.clip((139+np.minimum(s,0))/20,0,1)**.6)&(s<-15); sh&=s>-139; dith(p,sh,.86-np.abs(D-43)/11+(f-.5)*.2,('0e080c','32101c','682034','a83c50')); put(p,sh&(np.abs(((s+2)/11)%1-.5)<.06),'0e080c')
    hd=(np.abs(D-40)<7.5)&(s>18)&(s<98); dith(p,hd,.8-np.abs(D-42)/11,('140e18','2c2032','4e3c54')); di=hd&((np.abs(((s-20)/12)%1-.5)*12*1.25+np.abs(D-40))<7.4); dith(p,di,.85-np.abs(D-42)/11,GO); po=(np.abs(D-40)<8.6)&(s>=98)&(s<104); dith(p,po,.8-np.abs(D-43)/12,GO)
    for x,q,h in((-15,1.8,12.5),(17,2.8,19)): g_=(np.abs(s-x)<q)&(np.abs(D-40)<h); put(p,grow(g_,1),'050408'); dith(p,g_,.9-np.abs(D-45)/26,GO)
    b=(np.abs(D-40)<8)&(s>-13)&(s<14); p.glow(b*1.,['ffffff','ffc060','c8481a'],(2,8,18),(.7,.5,.4)); put(p,b,W); bx,by=C+40*np.cos(-np.pi/4),C+40*np.sin(-np.pi/4)
    for a,l in((-np.pi/4,34),(np.pi*.75,30),(np.pi/4,17),(-np.pi*.75,17)): U,V=ax(p,a,bx,by); put(p,(U>0)&(U<l)&(np.abs(V)<2.6*(1-U/l)),W)
    return p
R={'a':('23a_ap_phich',poster),'b':('23b_khe_sang',gap),'c':('23c_chan_kiem_nhat_thuc',guard),'d':('23d_net_muc',inked),'e':('23e_tro_va_lua',two),'f':('23f_vanh_mat_troi',ring)}
if __name__=='__main__': n,f=R[sys.argv[2]]; a=np.clip(f().a[:M,:M],0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/logo_{n}.png')
