import sys
from dark import *
from logos2 import sword
def keyhole():
    p=Pic(512,512); n=fbm(p.X,p.Y,2,90); D=np.hypot(p.X-256,p.Y-250); p.add(np.exp(-(D/250)**2)*(.35+n),'141026',.8); b=ring(p,256,250,186,-.85,w=1.6,k=1.1)
    head=(np.hypot(p.X-256,p.Y-176)<34).astype(np.float32); sh=np.maximum(head,p.poly([(246,196),(266,196),(272,344),(256,416),(240,344)],[(204,220),(256,219),(308,220),(296,234),(256,231),(216,234)])); sh=nd.gaussian_filter(sh,.8)
    p.glow(sh,['ffd9a0','ff8a3a','a8281a'],(4,16,60),(.7,.75,.7)); v=np.clip((p.Y-140)/270,0,1); p.a=p.a*(1-sh[...,None])+sh[...,None]*(c3('fffdf4')*(1-v[...,None])+c3('ffb45a')*v[...,None])*1.7
    e=nd.gaussian_filter((np.hypot((p.X-256)/.42,(p.Y-262))<30).astype(np.float32),1.2)*0; flare(p,*b,260); return p
def eye():
    p=Pic(512,512); x,y=p.X-256,p.Y-256; up=-118*(1-np.abs(x/222)**1.9); lo=92*(1-np.abs(x/222)**2.3); tilt=.07*x*np.sign(x)*0; ins=(np.abs(x)<222)&(y>up)&(y<lo); D=np.hypot(x,y+6); A=np.arctan2(y+6,x)
    n=fbm(p.X,p.Y,5,40); p.add(ins*np.exp(-(D/190)**2)*(.3+n*.8),'2a1030',.9)
    g=np.random.default_rng(8); N=g.random(180); t=(A/(2*np.pi)*180)%180; i=np.floor(t).astype(int)%180; f=t%1; f=f*f*(3-2*f); R=N[i]*(1-f)+N[(i+1)%180]*f; w=np.clip(.5+x/90*.5,0,1)[...,None]; col=c3('ff8a3a')*(1-w)+c3('8f86ff')*w
    iris=np.exp(-np.maximum(D-62,0)/(10+26*R))*(D>=60)*ins; p.a+=(iris*1.25)[...,None]*col; p.add(np.exp(-((D-61)/2.2)**2)*ins,'fff4e6',1.5); p.cover((D<59).astype(np.float32),'020204')
    sl=p.poly([(256,170),(263,214),(265,270),(256,338),(247,270),(249,214)],soft=.6)*ins; p.glow(sl,['ffe9c0','ff8a3a','a8281a'],(3,10,30),(.8,.6,.4)); p.add(sl,'ffffff',2)
    for ed,c,k in((up,'ffb070',1.),(lo,'9a92ff',.7)):
        d=np.abs(y-ed)/np.sqrt(1+(np.gradient(ed,axis=1)*Q)**2); a=np.clip(1-np.abs(x)/222,0,1)**.5*(np.abs(x)<222); th=1+7*np.clip(1-np.abs(x)/222,0,1); p.add(np.exp(-(d/th*1.6)**2)*a,c,1.1*k); p.add(np.exp(-(d/th*4)**2)*a,'fff6ea',1.*k); p.add(np.exp(-d/16)*a*(~ins),c,.22*k)
    dr=p.poly([(256,366),(261,384),(263,394),(256,404),(249,394),(251,384)],soft=.7); p.glow(dr,['ffb070','e0561e','a8281a'],(3,9,24),(.6,.5,.3)); p.add(dr,'ffe0b0',1.4); return p
def smooth(P,n=14):
    """a closed curve through the points"""
    P=np.array(P,float); o=[]; m=len(P)
    for i in range(m):
        a,b,c,d=P[i-1],P[i],P[(i+1)%m],P[(i+2)%m]
        for t in np.linspace(0,1,n,endpoint=False): o.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o
def hoodshape(p,cx=256,cy=0,k=1.):
    L=[(256,46),(214,84),(176,140),(160,206),(166,268),(176,306),(120,346),(62,392),(26,456),(6,560)]; return p.poly(smooth([(cx+(x-256)*k,cy+y*k) for x,y in L+[(512-x,y) for x,y in L[:0:-1]]]))
def rim(p,m,warm='ffa050',cold='9a92ff',w=1.6,k=1.,top=.35):
    """light that catches the edge of a dark shape, fire from the left, moon from the right"""
    g=nd.gaussian_filter(m,w*Q); gy,gx=np.gradient(g); n=np.hypot(gx,gy)+1e-9; e=n/n.max(); l=np.clip(gx/n-gy/n*-top,0,1); q=np.clip(-gx/n+gy/n*top,0,1); up=np.clip(gy/n,0,1)*.35; p.add(e**1.3*(l+up*.6)*m,warm,2.6*k); p.add(e**1.3*(q+up*.6)*m,cold,2.6*k); g2=nd.gaussian_filter(m,w*5*Q); gy,gx=np.gradient(g2); n=np.hypot(gx,gy)+1e-9; e=n/n.max(); p.add(e**1.6*np.clip(gx/n,0,1)*m,warm,.35*k); p.add(e**1.6*np.clip(-gx/n,0,1)*m,cold,.35*k)
def hood():
    p=Pic(512,512); n=fbm(p.X,p.Y,9,120); p.add(np.exp(-(np.hypot(p.X-256,p.Y-190)/250)**2)*(.35+n),'2a1f4a',1.1); m=hoodshape(p); p.cover(m,'040308'); rim(p,m,w=1.5,k=1.05)
    f=p.poly(smooth([(256,112),(206,150),(188,220),(202,290),(236,340),(256,356),(276,340),(310,290),(324,220),(306,150)])); e=nd.gaussian_filter(f,1.3*Q); gy,gx=np.gradient(e); q=np.hypot(gx,gy); q/=q.max(); p.add(q**1.2*np.clip(1-(p.Y-110)/230,0,1)*(p.X<256),'ffa050',.75); p.add(q**1.2*np.clip(1-(p.Y-110)/230,0,1)*(p.X>=256),'9a92ff',.75); p.cover(nd.gaussian_filter(f,2*Q),'010102')
    for a,b,c in((210,356,150),(236,372,206),(302,356,362),(276,372,306),(176,352,96),(336,352,416)):
        t=np.clip((p.Y-b)/(512-b),0,1); x0=a+(c-a)*t**1.2; p.add(np.exp(-((p.X-x0)/(1.2+3*t))**2)*(p.Y>b)*t*(1-t*.5)*m,'ffa050' if a<256 else '9a92ff',.5)
    D=np.hypot(p.X-256,p.Y-228); t=Pic(512,512,'000000'); b=ring(t,256,228,40,-.8,w=1.2,rays=1.1,k=1.35,spread=2.6); p.a+=t.a*(D>39)[...,None]; flare(p,*b,130); return p
def planted():
    p=Pic(512,512); hz=318; n=fbm(p.X,p.Y,4,110); p.add(np.exp(-(np.hypot(p.X-256,p.Y-240)/230)**2)*(.3+n)*(p.Y<hz),'1a1230',1.); t=Pic(512,512,'000000'); b=ring(t,256,206,150,-.75,w=1.5,k=1.05); up=(p.Y<hz).astype(np.float32)[...,None]; p.cover((np.hypot(p.X-256,p.Y-206)<149).astype(np.float32)*up[...,0],'030306',.9); p.a+=t.a*up; 
    rip=2.6*np.sin(p.Y*.21+np.sin(p.X*.03)*1.5)*np.clip((p.Y-hz)/110,.05,1)+1.2*np.sin(p.Y*.47); my=2*hz-p.Y; src=nd.map_coordinates(t.a[...,0]+t.a[...,2],[np.clip(my*Q,0,1023),np.clip((p.X+rip)*Q,0,1023)],order=1); p.add(src*(p.Y>=hz),'8a3040',.35)
    q=lambda P:[(x,2*hz-y) for x,y in P]; dem=[(150,318),(160,286),(196,262),(222,250),(226,222),(214,206),(196,190),(182,160),(186,126),(202,160),(226,178),(240,170),(256,166),(272,170),(286,178),(310,160),(326,126),(330,160),(316,190),(298,206),(286,222),(290,250),(316,262),(352,286),(362,318)]
    m=p.poly(q(dem)); sh=nd.map_coordinates(m,[p.Y*Q,(p.X+rip*.8)*Q],order=1); red=np.exp(-(np.hypot((p.X-256)/150,(p.Y-hz-90)/110))**2)*(p.Y>=hz); p.add(red*(.5+.6*n),'8c1720',.95); p.cover(sh*(p.Y>=hz),'050206',.97); ed=np.abs(nd.gaussian_gradient_magnitude(sh,1.2*Q)); p.add(ed/ed.max()*(p.Y>hz),'ff5a48',.55)
    for sx in(-1,1): e=p.poly([(256+sx*8,434),(256+sx*27,427),(256+sx*24,436),(256+sx*12,440)],soft=.8); p.glow(e,['ff7a5a','d0342e','8c1720'],(3,8,20),(.7,.5,.3)); p.add(e,'fff0d8',1.6)
    p.add(np.exp(-((p.Y-hz)/1.2)**2)*np.exp(-((p.X-256)/190)**2),'ffd0a0',.9)
    solid(p,lambda r:np.where(r[...,1]>-.93,sword(np.stack([r[...,0],-(r[...,1]-.42),r[...,2]],-1),1.9,.085,.06,.3),1.),256,196,264,wl=(-.9,.3,.2),cl=(.9,.2,.2),k=1.15); flare(p,*b,240); return p
def crown():
    p=Pic(512,512); n=fbm(p.X,p.Y,7,100); p.add(np.exp(-(np.hypot(p.X-256,p.Y-250)/220)**2)*(.3+n),'1c1024',1.); b=ring(p,256,250,196,-1.2,w=1.4,k=.95)
    def f(q0):
        q=rot(q0-V(0,-.06,0),'x',.36); x,y,z=q[...,0],q[...,1],q[...,2]; r=np.hypot(x,z); band=np.maximum(np.abs(r-.6)-.03,np.abs(y+.32)-.085); band=np.minimum(band,np.hypot(r-.61,np.abs(y+.32)-.085)-.03); d=band
        a=np.arctan2(x,z); k=9; st=2*np.pi/k; i=np.round(a/st); al=a-i*st; tx=np.sin(al)*r; rz=np.cos(al)*r-.6; L=np.where(np.abs(i)%2==0,1.02,.76); yy=y+.25; w=.082*np.clip((L-yy)/.42,0,1)**.7; bl=(np.abs(tx)/np.maximum(w,.004)+np.abs(rz)/.035-1)*.016; bl=np.maximum(np.maximum(bl,yy-L),-yy); d=np.minimum(d,bl)
        st2=ball(np.stack([np.sin(al)*r,y+.32,np.cos(al)*r-.64],-1),(0,0,0),.045); return np.minimum(np.minimum(d,st2),.06)
    solid(p,f,256,250,360,wl=(-.9,.3,.02),cl=(.93,.22,.0),k=1.05)
    for sx in(-1,1): e=p.poly([(256+sx*16,392),(256+sx*46,381),(256+sx*42,394),(256+sx*24,400)],soft=.8); p.glow(e,['ff9a5a','d0342e','8c1720'],(4,11,30),(.8,.6,.45)); p.add(e,'fff0d8',1.7)
    flare(p,*b,220); return p
R={'1':('1_o_khoa',keyhole),'2':('2_con_mat',eye),'3':('3_ke_khong_mat',hood),'4':('4_bong_duoi_nuoc',planted),'5':('5_vuong_mien_kiem',crown)}
if __name__=='__main__': n,f=R[sys.argv[2]]; f().out().save(f'{sys.argv[1]}/logo_{n}.png'); print(n)
