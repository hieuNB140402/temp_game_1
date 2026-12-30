"""The katana again, drawn from how the things behave: fire is hot air that rises off the grip (a small simulation), the sheath is lacquered wood that the wind takes as ash, the grip is cord crossed over ray skin."""
import sys
from logo21 import *
def fire(src,steps=150,seed=4,rise=1.0,cool=.016):
    """heat on 128 x 128 cells, carried up by itself and stirred by slow eddies"""
    g=np.random.default_rng(seed); T=np.zeros((128,128)); yy,xx=np.mgrid[0:128,0:128].astype(float)
    noi=[nd.gaussian_filter(g.normal(size=(384,128)),s,mode='wrap') for s in(3.2,6.5)]; noi=[q/q.std() for q in noi]; fl=nd.gaussian_filter(g.normal(size=(384,128)),(3,1.6),mode='wrap'); fl/=fl.std()
    for k in range(steps):
        o=(k*1.15)%256; ro=lambda q,s:np.roll(q,int(k*s),0)[:128]
        psi=ro(noi[0],1.)*1.5+ro(noi[1],.7)*4.2; vy,vx=np.gradient(psi); vx,vy=vy,-vx; up=rise*(.5+1.35*np.clip(T,0,1)); T=nd.map_coordinates(T,[yy+up-vy*.9,xx-vx*1.05],order=1,mode='constant'); T=np.clip(T-cool*(1+.75*np.clip(ro(fl,1.),-1,3)),0,None); T=np.maximum(T,src*np.clip(.82+.34*ro(fl,.6),0,1.15))
    return T
def pad(q): z=np.zeros((256,256)); z[:128,:128]=q; return z
def katana2(bare,gu=8,a=-.72,cx=C+1,cy=C+11):
    p,n,f=base(); u,v0=ax(p,a,cx,cy); cv=lambda U:-.0011*(U-2)**2+1.5; v=v0-cv(u); g=np.random.default_rng(5); u0=gu-bare; mid=(gu-6+u0)/2+1; L=u<mid
    at=lambda U,V:(cx+U*np.cos(a)-(V+cv(U))*np.sin(a),cy+U*np.sin(a)+(V+cv(U))*np.cos(a)); d=np.hypot(u-mid,v); e=gu+57
    dith(p,FULL,.40-d/120+(n-.5)*.3,('06050b','0b0912','140f1c','20172a'))
    waist=6.1-.9*np.sin(np.clip((u-gu-3)/(e-gu-3),0,1)*np.pi); gr=(u>gu+3)&(u<e)&(np.abs(v)<waist)
    # fire: fed by the grip, stronger toward its end
    src=((gr|((u>=e)&(u<e+4)&(np.abs(v)<5)))*np.clip((u-gu-10)/26,0,1)**.8*(v<1))[:128,:128]; T=pad(fire(src*.95,cool=.0225,rise=1.05,seed=7)); p.glow(np.clip(T,0,1)*.8,['f07a26','8a2a14'],(4,14),(.38,.45))
    H=T+(D4-.5)*.07
    for t,c in((.10,'3a0e10'),(.20,'7a1c12'),(.33,'c0401a'),(.50,'ee7a24'),(.70,'ffbe54'),(.90,'fff0bc')): put(p,H>t,c)
    # sheath: lacquer over wood
    hw=6.8; front=u+(n-.5)*12+(f-.5)*10; body=(np.abs(v)<hw)&(u<u0)&(u>-90); lost=np.clip((-56-front)/16,0,1); sh=body&(lost<.45+(f-.5)*1.1)&(front>-70)
    put(p,grow(sh,1)&~sh&(u<u0)&(u>-60),'05040a'); z=v/hw; lac=.40-np.abs(z+.25)*.42+.9*np.exp(-((z+.45)/.13)**2)*(.75+.25*np.sin(u*.21))+.24*np.exp(-((z-.72)/.16)**2); lac+=.16*lost; dith(p,sh,lac+(f-.5)*.06,('120d22','241a44','40327a','7260c0','b8aaf6','f2ecff'))
    ed=sh&~(shift(sh,1,0)&shift(sh,0,-1))&(u<-58); put(p,ed&(D4<.55),'b0a2f0'); em=ed&(f>.60); put(p,em,'efe9ff')
    k=np.hypot((u-u0+15)/3.6,(v+hw+.6)/2.6)<1; put(p,grow(k,1),'05040a'); dith(p,k,.8-np.abs(v+hw+1.4)/4,('1c1534','6452ac','b0a2f0'))   # the knob for the cord
    for i in range(3): c_=sh&(np.abs(u-(u0-11.5-i*2.3)-np.abs(v)*.10)<.8); put(p,c_,'8a2a30'); put(p,c_&(v<-1.5)&(v>-4.5),'d8584a')
    x0,y0=at(u0-15,hw); 
    for t_ in range(30):   # the cord hangs and sways
        s=t_/29; 
        for j,(sx,ln) in enumerate(((3.2,15),(-1.2,10))): put(p,np.hypot(p.X-(x0+sx*np.sin(s*2.6+j)*1.2+j*1.5),p.Y-(y0+s*ln))<(.75 if s<.84 else 1.25),'8a2a30' if s<.86 else 'd8584a')
    X0,Y0=at(-50,0)
    for i in range(80):   # ash: leaves the edge, lifts and thins out on the wind
        s=g.random()**1.5; U=-56-36*s; V=g.normal(0,3.6+10*s)-15*s*s; x,y=at(U,V); q=(1.8-1.1*s)*g.uniform(.45,1.1); put(p,P(p,tr([(-q*1.4,0),(-q*.2,-q*.8),(q*1.3,.1),(0,q*.7)],x,y,1.,g.uniform(-.9,.9)-.5)),('efe9ff','b0a2f0','6452ac','33285e')[int(np.clip(s*3.0+g.uniform(.2,1.5),0,3))])
    # steel
    b=(u>=u0)&(u<=gu)&(np.abs(v)<5.9); put(p,grow(b,1),'05040a'); p.glow(b*1.,['ffe8d8','b8688a'],(3,12),(.6,.42)); dith(p,b,.62+.10*np.sin(u*.17+1)-(v+4)*.012,('a89cc4','c6bed8','e2dcec')); put(p,b&(v<-3.7),'8f82ac'); put(p,b&(np.abs(v+3.7)<.55),W); put(p,b&(v>1.9+1.*np.sin(u*.62)+.6*np.sin(u*1.7+1)),W)
    r_=5.2
    for h,c1,c2 in((u<mid,'7a64d8','a896f4'),(u>=mid,'ee7a24','ffbe54')): rays(p,u-mid,v,r_-.3,5,26,c1,3,b&h); put(p,(d<r_)&h&b,c2)
    put(p,d<r_-1.2,'06050a')
    m=(np.abs(u-u0+.6)<1.8)&(np.abs(v)<7.4); put(p,grow(m,1),'05040a'); dith(p,m,.35-np.abs(v)/18+.7*np.exp(-((v+3.2)/1.2)**2),('241a3c','5a4a8a','b0a2f0','efe9ff'))
    m=(u>gu-5.5)&(u<gu)&(np.abs(v)<6.2); dith(p,m,.42-np.abs(v)/22+.6*np.exp(-((v+2.6)/1.3)**2),('5a3a14','a8701f','eec050','fff2c4')); put(p,m&(u<gu-4.6),'5a3a14')
    # grip: skin first, then the cords over it, each with a lit and a dark side
    put(p,grow(gr,1),'07040a'); P_=8.2; s=(u-gu-3)/P_; dith(p,gr,.78-np.abs(v+1)/9+0,('8a7a62','c8b890','efe4c4','fffaea'))
    for k in(0,1):   # two families of cord, crossing in the middle
        ph=(s+(.5 if k else -.5)*(v/waist)*1.)%1; c_=gr&(np.abs(ph-.5)<.285); q=(ph-.5)/.285*(1 if k else -1); dith(p,c_,.50-q*.26-np.abs(v+1.6)/15,('14060a','320c14','5c1820','8e2a2c','c4483c')); put(p,c_&(np.abs(np.abs(ph-.5)-.285)<.04),'14060a')
    mk=gr&(np.hypot((u-(gu+3+P_*3.5))/5.4,v/1.5)<1); put(p,mk,'eec050'); put(p,mk&(v<-.4),'fff2c4')   # the little ornament under the cord
    lit=gr&~shift(gr,0,1); put(p,lit&(u>gu+14),'ffbe54')
    m=(u>=e-1)&(u<e+5)&(np.abs(v)<np.sqrt(np.clip(1-((u-e+1)/6.4)**2,0,1))*2.2+4.2); put(p,grow(m,1),'07040a'); dith(p,m,.30-np.abs(v)/20+.55*np.exp(-((v+2.4)/1.4)**2),('241a1c','4a3a34','a8701f','eec050','fff2c4')); put(p,m&(np.abs(u-e)<.7),'eec050')
    # guard: iron, an edge of worn gold
    E=np.hypot((u-gu-1)/4.3,v/15.5); E2=np.hypot((u-gu+.6)/4.3,v/15.5); m=E<1; put(p,grow(m|(E2<1),1),'07040a'); put(p,(E2<1)&~m,'6a4818'); dith(p,m,.40-(v+5)/40+(f-.5)*.28,('17131a','2a242c','443a40','6e5e5c')); put(p,m&(E>.82),'a8701f'); put(p,m&(E>.82)&(v<-2),'eec050'); put(p,m&(E>.82)&(v<-9),'fff2c4')
    for z in(-9.6,9.6): put(p,np.hypot((u-gu-1)/1.7,(v-z)/2.7)<1,'07040a')
    m=(u>gu+.6)&(u<gu+4.6)&(np.abs(v)<6.2); dith(p,m,.34-np.abs(v)/20+.55*np.exp(-((v+2.4)/1.4)**2),('241a1c','4a3a34','a8701f','eec050','fff2c4')); put(p,m&(np.abs(u-gu-4.2)<.5),'eec050')
    for i in range(24):
        x,y=at(g.uniform(26,68),0); y-=g.uniform(14,46); x+=g.normal(0,7); put(p,(np.abs(p.X-x)<.6)&(np.abs(p.Y-y)<g.uniform(.5,1.3)),('ffbe54','ee7a24','c0401a')[int(g.integers(3))])
    return p
R={'1':('23n1_katana_tu_nhien',lambda:katana2(30,10)),'2':('23n2_katana_tu_nhien',lambda:katana2(42,14))}
if __name__=='__main__': n,f=R[sys.argv[2]]; a=np.clip(f().a[:M,:M],0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/logo_{n}.png')
