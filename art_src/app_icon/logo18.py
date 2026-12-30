"""Six more marks that only hint (128 cells a side, four points a cell)."""
import sys
from logo17 import *
C=63.5
# 19 the last drop holds the sun
def drop():
    p,n,f=base(); X=p.X-C; Y=p.Y-78; dith(p,FULL,.62-np.hypot(X,Y)/120+(n-.5)*.4,('0a0407','18070b','2c0a10','460e14'))
    e=p.Y<16-X*.16; put(p,e,'0a0407'); b=e&(p.Y>4-X*.16); dith(p,b,.45+X/150+(f-.5)*.3,('3a3446','6e6880','b4aec4','f2eef8')); l=np.abs(p.Y-16+X*.16)<1; put(p,l,W)
    yy=p.Y; t=np.clip((yy-26)/88,0,1); w=np.where(yy<82,34*np.sin(np.clip((yy-24)/58,0,1)*np.pi/2)**2.1,np.sqrt(np.clip(34**2-((yy-82)*1.06)**2,0,None))); m=(np.abs(X)<w)&(yy>24)&(yy<114); dith(p,m,.72-np.hypot(X+10,yy-66)/76+(f-.5)*.22,('3a0810','7a0e18','b8181e','e83a30','ff8a6a')); d=nd.distance_transform_edt(m); put(p,m&(d<1.6),'ff8a6a'); put(p,m&(d<1.6)&(X>8),'7a0e18')
    st=(np.abs(X)<1.1)&(yy>15)&(yy<30); put(p,st,'e83a30')
    D=np.hypot(X,yy-85); A=np.arctan2(yy-85,X); r=np.random.default_rng(3).random(48)[np.floor((A/(2*np.pi)+.5)*48).astype(int)%48]; fz=1-np.abs(((A/(2*np.pi)*48)%1)-.5)*2; co=(D<17.5+7*r*fz)&m; put(p,co,'ffb06a'); put(p,(D<18)&m,'fff4dc'); put(p,D<16,'0a0407'); h=np.hypot((X+14)*1.6,(yy-68)*.7+(X+14)*.5)<3.6; put(p,h&m,'ffe8d8'); return p
# 20 a door not quite shut; what the light draws on the floor
def door():
    p,n,f=base(); X=p.X-C; hz=66; dith(p,FULL,.30-np.abs(X)/150+(n-.5)*.35,('07060b','0d0b14','161220','221a30')); fl=p.Y>=hz; dith(p,fl,.42-np.abs(X)/110-(p.Y-hz)/190+(f-.5)*.3,('07060b','120d18','241828','402438'))
    for s in(-1,1):   # the leaves of the door, nailed
        q=(np.abs(X-s*24)<19)&(p.Y>6)&(p.Y<hz); put(p,q&((np.abs(np.abs(X-s*24)-19)<1)|(np.abs(p.Y-7)<1)),'221a30')
        for y in(16,36,56):
            for x in(10,38): put(p,np.hypot(X-s*x,p.Y-y)<1.5,'3a2c4a')
    sl=(np.abs(X)<1.8)&(p.Y>5)&(p.Y<hz); p.glow(sl*1.,['ffd68a','f4802e','8a2a1a'],(2,7,16),(.7,.5,.5)); put(p,sl,W); y=p.Y-hz
    w=np.where(y<48,2.2+y*.11,0); w=np.where((y>=0)&(y<5),1.8+y*.1,w); w=np.where((y>=8)&(y<12.5),21-np.abs(y-10)*.8,w); w=np.where((y>=12.5)&(y<46),4.6,w); w=np.where((y>=46)&(y<58),4.6*np.clip((58-y)/12,0,1),w); w=np.where((y>=0)&(y<8),2.2,w); sw=(np.abs(X)<w)&(y>=0); p.glow(sw*1.,['ffb45a','b8381a'],(2,8),(.55,.45)); dith(p,sw,1.-y/92+(f-.5)*.3,('b8381a','f4802e','ffd68a','fffbe8')); put(p,sw&(np.abs(X)<.8)&(y>14)&(y<44),'f4802e'); return p
# 21 crescent, sun, blade: a sign, or something with horns
def sigil():
    p,n,f=base(); X=p.X-C; Y=p.Y; dith(p,FULL,.95-np.hypot(X,Y-60)/140+(n-.5)*.35,('5a0c10','8c1416','b81e1c','d83026'))
    a=np.hypot(X,Y-38)<37; b=np.hypot(X,Y-24)<33.5; c=a&~b; su=np.hypot(X,Y-37)<13; k=(np.abs(X)<np.clip((122-Y)/11,0,1)*5.6)&(Y>70)&(Y<122); g_=(np.abs(X)<21-np.abs(Y-86)*1.6)&(np.abs(Y-86)<3.4); m=c|su|k|g_; put(p,grow(m,1)&(D4<.5),'5a0c10'); put(p,m,'0c0609'); put(p,m&~shift(m,1,1),'3a0c12'); br=(fbm(p.X*.7,p.Y*2.4,9,5)>.70)&m; put(p,br,'2a0a0e')
    q=np.hypot(X,Y-37); A=np.arctan2(Y-37,X); put(p,(q<11)&(q>=9.6),'ffd9a0'); put(p,(q<9.6),'0c0609'); fz=1-np.abs(((A/(2*np.pi)*16)%1)-.5)*2; put(p,(q>=15.5)&(q<17+3.5*fz)&(fz>.3)&(Y<48),'0c0609')
    for s in(-1,1): put(p,np.hypot(X-s*30,Y-86)<1.6,'0c0609'); put(p,np.hypot(X-s*36,Y-86)<1,'0c0609')
    put(p,(np.abs(X)<.8)&(Y>92)&(Y<112),'d83026'); return p
# 22 two who look at each other; between them a blade
def faces():
    p,n,f=base(); X=p.X-C; L=[(0,0),(34,0),(38,14),(41,26),(42,36),(39,41),(43,46),(51,57),(48,61),(44,62),(45,66),(49,69),(46,72),(49,76),(45,80),(46,87),(41,93),(30,97),(28,107),(32,128),(0,128)]
    R_=[(128,0),(98,0),(104,12),(98,20),(90,22),(85,33),(88,41),(83,47),(77,56),(79,62),(85,64),(80,67),(83,70),(79,71),(81,75),(78,77),(82,82),(78,90),(84,98),(97,101),(101,112),(97,128),(128,128)]
    dith(p,FULL,.5+(n-.5)*.3,('060509','0a080f')); a=P(p,L); b=P(p,R_); dith(p,a,p.X/62+(n-.5)*.55,('2a0c0e','7a2414','d85a20','ffb050','fff0c0')); dith(p,b,(128-p.X)/62+(n-.5)*.55,('140e30','382a7c','7258cc','b4a0f6','f4eeff'))
    put(p,a&~shift(a,-1,0),W); put(p,b&~shift(b,1,0),W); w=np.where((p.Y>12)&(p.Y<84),2.6*np.clip((p.Y-12)/12,0,1),0); w=np.where((p.Y>=84)&(p.Y<88),13,w); w=np.where((p.Y>=88)&(p.Y<104),1.8,w); w=np.where((p.Y>=104)&(p.Y<110),3.2,w); k=np.abs(X-.5)<w; k=k&~a&~b; p.glow(k*1.,['ffffff'],(3,),(.35,)); put(p,k,W); put(p,k&(X>.5),'b8a8c8')
    for x,y,s,c in((37,45,1,'2a0c0e'),(90,47,-1,'140e30')): e=P(p,[(x,y),(x-s*9,y-3.4),(x-s*8,y+1.6)]); put(p,e,c)
    return p
# 23 drawn by a finger's width
def drawn():
    p,n,f=base(); a=-.62; ux,uy=np.cos(a),np.sin(a); u=(p.X-C)*ux+(p.Y-C)*uy; v=-(p.X-C)*uy+(p.Y-C)*ux; dith(p,FULL,.35-np.abs(v)/160+(n-.5)*.3,('08060a','0e0a10','1a1016'))
    sh=(np.abs(v)<15); s1=sh&(u<-23); s2=sh&(u>31); dith(p,s1,.62-np.abs(v+7)/17+(f-.5)*.2,('0e080c','26101a','48182a','7a2a3c')); put(p,s1&(np.abs(((u+v*.0)/9)%1-.5)<.06),'0e080c')
    k=s2; dith(p,k,.62-np.abs(v+7)/17,('0e080c','241820','443040','6a5060')); w=(np.abs((((u-31)/11)%1-.5)*22)+0*v); di=k&(np.abs(((u-31)/13)%1-.5)*13*1.6+np.abs(v+1)<8.5); dith(p,di,.8-np.abs(v+4)/14,('5a3a14','b87a2a','f4c45a','fff0b8'))
    for x,q in((-23,2.6),(27,4.4)): g_=(np.abs(u-x)<q)&(np.abs(v)<(17.5 if q<3 else 30)); put(p,grow(g_,1),'08060a'); dith(p,g_,.8-np.abs(v+8)/34+(f-.5)*.2,('5a3a14','b87a2a','f4c45a','fff0b8'))
    b=(u>-20)&(u<22)&(np.abs(v)<12.5); p.glow(b*1.,['ffe0b0','b8481a'],(3,12),(.35,.35)); dith(p,b,.98-np.abs(v+4)/24+(f-.5)*.16,('6a6478','a8a2b8','dcd6e4','ffffff')); ha=b&(v>5.5+np.sin(u*.8)*1.1); dith(p,ha,.95-(v-6)/14,('b4aec4','f6f2fa','ffffff'))
    D=np.hypot(u-1,v+2.5); A=np.arctan2(v+2.5,u-1); r=np.random.default_rng(3).random(40)[np.floor((A/(2*np.pi)+.5)*40).astype(int)%40]; fz=1-np.abs(((A/(2*np.pi)*40)%1)-.5)*2; put(p,b&(D<10+5*r*fz),'f4802e'); put(p,b&(D<9.6),'ffe0a0'); put(p,b&(D<8.2),'08060a'); return p
# 24 broken, and mended with gold
def mended():
    p,n,f=base(); X=p.X-C; Y=p.Y-C; D=np.hypot(X,Y); dith(p,FULL,.5-D/170+(n-.5)*.35,('0c1416','122022','1a2e30','264244')); m=D<52; dith(p,m,.5-np.hypot(X+18,Y+20)/110+(n-.5)*.35,('050608','0c0e12','181c22','2a3038')); put(p,m&(D>50.4),'4a5a62'); put(p,m&(D>50.4)&(X+Y>0),'181c22')
    im=Image.new('L',(1024,1024)); d=ImageDraw.Draw(im); g=np.random.default_rng(21)
    def line(q,w):
        for i in range(len(q)-1): d.line([(q[i][0]*4,q[i][1]*4),(q[i+1][0]*4,q[i+1][1]*4)],fill=255,width=int(w*4)); d.ellipse([q[i+1][0]*4-w*2,q[i+1][1]*4-w*2,q[i+1][0]*4+w*2,q[i+1][1]*4+w*2],fill=255)
    def jag(a,b,k,s): return [a]+[(a[0]+(b[0]-a[0])*t+g.normal(0,s),a[1]+(b[1]-a[1])*t+g.normal(0,s)) for t in np.linspace(0,1,k)[1:-1]]+[b]
    B=P(p,[(63.5,14),(67,24),(66.4,38),(68,52),(66.6,66),(68,81),(59,81),(60.4,68),(59,54),(60.6,40),(59.6,25)])|P(p,[(40,80),(52,81.5),(63,80),(76,81.8),(88,79.5),(87,84),(76,86),(63,84.6),(50,86),(41,84.4)])|P(p,[(61.6,84),(65.6,84),(65,94),(66,104),(61.4,104),(62.2,95)])|(np.hypot(p.X-63.6,p.Y-107)<3.6)
    if 0: line(jag((62,12),(64,80),9,1.1),3.4); pass
    for a,b in(((60,36),(33,24)),((67,54),(103,33)),((60,60),(16,46)),((88,81),(114,72)),((40,82),(17,87)),((63,109),(56,114)),((38,51),(24,64)),((88,42),(98,58))): line(jag(a,b,6,1.6),.9)
    G=(np.array(im.resize((256,256),Image.BOX))>110)&(D<51)|B; p.glow(G*1.,['ffb43a','8a4a14'],(1.5,6),(.4,.4)); put(p,shift(G,1,1)&m&~G,'050608'); dith(p,G,.72-np.hypot(X+6,Y+22)/110+(f-.5)*.5,('b87a1c','f0b43a','ffe07a','fffbe0')); 
    for i in range(26): a=g.uniform(0,6.3); r=g.uniform(54,61); put(p,np.hypot(X-np.cos(a)*r,Y-np.sin(a)*r)<g.uniform(.5,1.1),'f0b43a')
    return p
R={'19':('19_giot_cuoi',drop),'20':('20_canh_cua_he',door),'21':('21_dau_an',sigil),'22':('22_doi_mat',faces),'23':('23_rut_mot_gang',drawn),'24':('24_va_bang_vang',mended)}
if __name__=='__main__': n,f=R[sys.argv[2]]; a=np.clip(f().a[:M,:M],0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/logo_{n}.png')
