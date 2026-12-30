"""Six marks that only hint: no figure, no scene, one idea each, few tones (128 cells a side, four points a cell)."""
import sys
from logo15 import *
M=128
def base(): p=Pic(256,256); return p,fbm(p.X,p.Y,6,34),fbm(p.X,p.Y,7,7)
def dith(p,m,t,cols): grad(p,m,np.clip(t,0,.99),cols,1.)
# 13 the dead sun, cut once
def cut():
    p,n,f=base(); a=-.92; ux,uy=np.cos(a),np.sin(a); d=(p.X-64)*-uy+(p.Y-64)*ux; u=(p.X-64)*ux+(p.Y-64)*uy; dith(p,FULL,.55-np.hypot(p.X-64,p.Y-64)/150+(n-.5)*.4,('08060c','100b16','1a1020','28142a'))
    for s,c in((1,('5a1410','b8381a','f4802e','ffd68a')),(-1,('2a1c5a','5a44b0','9c86ea','ddd0ff'))):
        cx,cy=64+ux*7*s-uy*3*s,64+uy*7*s+ux*3*s; D=np.hypot(p.X-cx,p.Y-cy); h=d*s>2.5; e=h&(D>=39)&(D<56); dith(p,e,1.-(D-39)/17+(f-.5)*.5-.12,('0c080e',)+c); put(p,h&(D<39),'050408'); put(p,h&(D<39)&(D>=37.6),W)
    w=3.1*np.clip(1-np.abs(u)/78,0,1)**.8; k=np.abs(d)<w; p.glow(k*1.,['ffffff','c86a8a'],(1.5,8),(.4,.35)); put(p,k,W); return p
# 14 a moon behind a heavy lid: an eye that is nearly shut; its pupil is a blade
def eye():
    p,n,f=base(); X=p.X-63.5; Y=p.Y-66; D=np.hypot(X,Y); A=np.arctan2(Y,X); fib=fbm(A*24+200,D*.3,4,4); dith(p,FULL,.5-D/150+(n-.5)*.4,('06070e','0a0c18','101428'))
    m=D<44; dith(p,m,.30+D/70+(fib-.5)*.7,('0e1230','28307a','5a64c0','a0aef0','e8eeff')); put(p,m&(D>42.4),W)
    b=np.abs(X)<np.where((Y>-60)&(Y<38),6.4*np.clip(1-((Y+4)/42)**2,0,1)**.7,0); g_=(np.abs(X)<13)&(np.abs(Y-20)<1.6); s_=(b|g_)&m; put(p,grow(s_,1)&m,'e8eeff'); put(p,s_,'06070e')
    lid=Y<-6+(X/44)**2*13+(n-.5)*1.5; put(p,lid&(D<46),'06070e'); e=np.abs(Y-(-6+(X/44)**2*13))<1.1; put(p,e&(D<45),'e8eeff')
    for i in range(-5,6): x=i*8.2; y0=-6+(x/44)**2*13; q=P(p,[(63.5+x-1.7,66+y0),(63.5+x*1.22,66+y0-15+abs(i)*1.1),(63.5+x+1.7,66+y0)]); put(p,q,'5a64c0' if abs(i)>2 else 'a0aef0')
    lo=(D>=44)&(D<50)&(Y>14); put(p,lo&(D4<np.clip((50-D)/6,0,1)*.6),'28307a'); q=np.hypot(X,p.Y-119)<np.clip((p.Y-112)/2.6,0,2.7); put(p,q,'d02a2a'); return p
# 15 two crescents that almost touch; the dark between them is a sword
def between():
    p,n,f=base(); X=p.X-63.5; dith(p,FULL,.4-np.hypot(X,p.Y-64)/200+(n-.5)*.3,('08070c','0e0b14','16101e')); y=p.Y; w=np.where(y<98,np.clip((y-10)/16,0,1)*7.5,0)+0.; w=np.where((y>=80)&(y<85),25-(np.abs(y-82.5)),w); w=np.where((y>=85)&(y<104),3.4,w); w=np.where((y>=104)&(y<112),np.sqrt(np.clip(20-(y-108)**2,0,20))+.6,w); w=np.where(y>=112,0,w); sw=np.abs(X)<w
    D=np.hypot(X,y-62); m=(D<54)&~sw
    for s,c in((-1,('3a0e0c','8c2414','e05a1e','ffa848','ffe8b0')),(1,('1a1440','40308c','7a64d8','b4a4f6','f0eaff'))):
        h=m&(X*s>0); i=np.hypot(X-s*-30,y-62)<np.where(True,58,0); dith(p,h,.98-(54-D)/62+(f-.5)*.35-.0,c); 
        hole=h&(np.hypot(X-s*4,y-60)<34)&(np.abs(X)>w+5); 
    ed=grow(sw,1)&(D<54)&~sw; put(p,ed&(X<0),'ffe8b0'); put(p,ed&(X>0),'f0eaff'); put(p,(np.abs(D-54)<.8)&(X<0)&~sw,'ffa848'); put(p,(np.abs(D-54)<.8)&(X>0)&~sw,'b4a4f6'); return p
# 16 one stroke of ink, one drop
def stroke():
    p,n,f=base(); X=p.X-62; Y=p.Y-62; D=np.hypot(X,Y); A=np.arctan2(Y,X); dith(p,FULL,.95-np.hypot(X,Y)/190+(n-.5)*.4,('b0a288','cfc3aa','e4dac4','f2ead8')); t=((A+1.05)%(2*np.pi))/(2*np.pi); br=fbm(D*1.6+20,A*5+60,3,3); w=17*(1-t)**.55+2.5+(n-.5)*7; r=41+3*np.sin(A*2+.6); s=np.abs(D-r)<w*.62; dry=(br>.52+.33*(1-np.clip(t*1.25,0,1)))&(t>.2); m=s&~dry&(t<.95); put(p,m,'0e0b0e'); put(p,m&(br>.56)&(D4<.4),'2a242a')
    a=-.92; d=(p.X-68)*-np.sin(a)+(p.Y-58)*np.cos(a); u=(p.X-68)*np.cos(a)+(p.Y-58)*np.sin(a); k=np.abs(d+(f-.5)*1.5)<4.6*np.clip((u+52)/60,0,1)*np.clip((62-u)/9,0,1)**.6; dr=(fbm(d*2+90,u*.18+90,5,3)>.66)&(u<4); put(p,k&~dr,'b8161a'); put(p,k&~dr&(d<-1)&(D4<.5),'e0382c')
    g=np.random.default_rng(4)
    for _ in range(18): b=g.uniform(0,6.3); q=g.uniform(50,62); x,y=62+np.cos(b)*q,62+np.sin(b)*q; put(p,np.hypot(p.X-x,p.Y-y)<g.uniform(.6,2),'0e0b0e')
    for x,y,q in((30,103,3.4),(24,111,1.8),(38,112,1.2)): put(p,np.hypot(p.X-x,p.Y-y)<q,'b8161a')
    return p
# 17 the sword stands alone; its shadow does not
def cast():
    p,n,f=base(); hz=50; X=p.X-63.5; dith(p,p.Y<hz,.3+(p.Y/hz)*.6-np.abs(X)/230+(n-.5)*.3,('0c0710','1c0c18','3c141c','7c2418','d85a20')); D=np.hypot(X,p.Y-hz); s=(D<27)&(p.Y<hz); put(p,(D<30)&(p.Y<hz),'ffd890'); put(p,s,'08050a')
    fl=p.Y>=hz; v=(p.Y-hz)/(128-hz); dith(p,fl,.93-v*.5-np.abs(X)/170+(f-.5)*.4,('4a1610','8c2c14','d8641e','f8a848','ffe0a0'))
    q=[(2.2,50),(3,64),(9,74),(16,79),(21,75),(25,66),(27,54+6),(31,70),(29,84),(22,92),(17,95),(21,106),(38,114),(52,129),(0,129),(0,50)]; sh=P(p,[(63.5+x,y) for x,y in q]+[(63.5-x,y) for x,y in q[::-1]],s=False)&fl; put(p,sh,'0a0609'); 
    for z in(-1,1): e=P(p,[(63.5+z*4,90),(63.5+z*12,85.5),(63.5+z*12.5,88.5),(63.5+z*6,92)]); p.glow(e*1.,['ff9a3a','b8381a'],(1.5,5),(.5,.4)); put(p,e,'fff0c0')
    b=(np.abs(X)<2.6)&(p.Y>=24)&(p.Y<54+np.abs(X)*-.0); put(p,grow(b,1),'08050a'); put(p,b,'fff6e0'); put(p,b&(X>0),'b88a7a'); g_=(np.abs(X)<9.5)&(p.Y>=21)&(p.Y<24.5); put(p,grow(g_,1),'08050a'); put(p,g_,'ffd890'); h=(np.abs(X)<1.7)&(p.Y>=11)&(p.Y<21); put(p,grow(h,1),'08050a'); put(p,h,'ffd890'); po=np.hypot(X,p.Y-10)<2.6; put(p,grow(po,1),'08050a'); put(p,po,'ffd890'); return p
# 18 the parry, heard and not seen: two waves meet
def waves():
    p,n,f=base(); c=(64,64); put(p,FULL,'08060c'); a=(-6,112); b=(134,16); Da=np.hypot(p.X-a[0],p.Y-a[1]); Db=np.hypot(p.X-b[0],p.Y-b[1]); L0=np.hypot(c[0]-a[0],c[1]-a[1]); L1=np.hypot(c[0]-b[0],c[1]-b[1]); side=(Da-L0)-(Db-L1)<0; C=np.hypot(p.X-64,p.Y-64)
    for S_,D,L,cs in((side,Da,L0,('4a120e','b8381a','f4802e','ffd68a')),(~side,Db,L1,('241a58','5a44b0','9c86ea','e6dcff'))):
        t=(L-D); k=t/7.6+.35; i=np.floor(k); w=(k%1); l=np.clip(1-t/92,0,1); on=S_&(t>-60)&(w<.30+.42*l+(f-.5)*.16); dith(p,on,l*1.15-C/300+(f-.5)*.25,cs)
    se=np.abs((Da-L0)-(Db-L1))<1.6; put(p,se,'08060c'); an=np.arctan2(p.Y-64,p.X-64)-2.36+np.pi; q=np.abs((an*4/np.pi)%2-1); st=C<4+30*np.clip(q-.72,0,1)**1.25*4*(np.abs(np.sin(an+.8))*.5+.6)
    put(p,grow(st,2),'08060c'); put(p,st,W); p.glow(st*1.,['ffffff','ffd68a'],(1.,5),(.3,.25)); return p
R={'13':('13_mot_nhat_cat',cut),'14':('14_con_mat_khep_ho',eye),'15':('15_khoang_toi_o_giua',between),'16':('16_mot_net_muc',stroke),'17':('17_cai_bong',cast),'18':('18_hai_lan_song',waves)}
if __name__=='__main__': n,f=R[sys.argv[2]]; a=np.clip(f().a[:M,:M],0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/logo_{n}.png')
