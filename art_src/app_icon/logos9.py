"""Aldric Veyr in a few flat shapes: the steel helm with its T of bronze, the short horns, the violet shield, the sword, a dead sun."""
import sys
from logos8 import *
S0,S1,S2,S3='1c1b2a','3f4157','7d8299','c9cede'; B0,B1,B2,B3='4a2016','a05428','e8985a','ffdcaa'; V0,V1,V2,V3='1e1030','43245c','7a4a9c','bb92dc'
def tr(q,cx,cy,k,a=0): c,s=np.cos(a),np.sin(a); return [(cx+k*(x*c-y*s),cy+k*(x*s+y*c)) for x,y in q]
mx=lambda q:[(-x,y) for x,y in q]
def helm(p,cx,cy,k,a=0,eyes=W,clip=None,shell=True,o=4):
    C=np.ones(p.X.shape,bool) if clip is None else clip; u=((p.X-cx)*np.cos(a)+(p.Y-cy)*np.sin(a))/k; v=(-(p.X-cx)*np.sin(a)+(p.Y-cy)*np.cos(a))/k; G=lambda *q,s=False:P(p,*[tr(x,cx,cy,k,a) for x in q],s=s)&C
    h=[(-36,-16),(-58,-22),(-76,-42),(-78,-70),(-66,-98),(-62,-72),(-54,-54),(-34,-46)]; L=G(h,s=True); R=G(mx(h),s=True)
    sh=G([(-46,-6),(-43,-40),(-26,-64),(0,-73),(26,-64),(43,-40),(46,-6),(47,34),(36,66),(0,90),(-36,66),(-47,34)],s=True)
    for m,c in((L,(B1,B2,B3)),(R,(V1,V2,V3))): put(p,grow(m,o)&C,INK); put(p,m,c[1]); put(p,m&~shift(m,0,int(5*k)),c[2]); put(p,m&~shift(m,0,-int(5*k)),c[0])
    if shell:
        put(p,grow(sh,o)&C,INK); grad(p,sh,np.clip(.78-np.abs(u+16)/80-(v+60)/420,0,.99),[S0,S1,S2,S3],.9); put(p,sh&~shift(sh,int(3*k),0),B3); put(p,sh&~shift(sh,-int(3*k),0),V3); put(p,sh&(np.abs(np.abs(u)-15)<.9)&(v<-20),S0)
        for i in range(3): put(p,sh&((np.hypot(np.abs(u)-30,v-(34+i*11)))<2.6),INK)
    f=G([(-7,-75),(7,-75),(8,-22),(50,-30),(50,14),(19,18),(15,82),(0,91),(-15,82),(-19,18),(-50,14),(-50,-30),(-8,-22)])
    if shell: f&=grow(sh,2)
    put(p,grow(f,max(2,o-1))&C,INK); put(p,f,B2); put(p,f&(u>0),B1); put(p,f&~shift(f,int(2*k)+1,int(2*k)),B3); t=G([(-43,-14),(0,-4),(43,-14),(42,3),(9,7),(6,74),(-6,74),(-9,7),(-42,3)]); put(p,grow(t,1)&C,B0); put(p,t,INK)
    for s,c in((-1,F3),(1,I3)):
        e=G([(s*12,-1),(s*34,-9),(s*31,-1),(s*20,2)]); put(p,e,c); put(p,e&shift(e,0,int(2*k)),eyes)
def shield(p,cx,cy,k,a=0,sun=True,o=4):
    q=[(-50,-58),(-26,-64),(0,-62),(26,-64),(50,-58),(52,-10),(40,30),(20,58),(0,76),(-20,58),(-40,30),(-52,-10)]; m=P(p,tr(q,cx,cy,k,a),s=True); n=P(p,tr([(x*.84,y*.84-1) for x,y in q],cx,cy,k,a),s=True); u=(p.X-cx)/k; put(p,grow(m,o),INK); put(p,m,B1); put(p,m&(u<0),B2); put(p,m&~shift(m,2,2),B3); put(p,grow(n,1),B0); grad(p,n,np.clip(.8-(u+50)/130-(p.Y-cy)/k/300,0,.99),[V0,V1,V2],.9)
    if sun:
        x,y=cx,cy-6*k; r=27*k; g=np.arctan2(p.Y-y,p.X-x); d=np.hypot(p.X-x,p.Y-y); [(put(p,(d<r*z)&n&(p.X<x),c0),put(p,(d<r*z)&n&(p.X>=x),c1)) for z,c0,c1 in((1.42,F1,I1),(1.26,F2,I2),(1.12,F3,I3))]; put(p,d<r,INK)
    return m
def sword(p,x0,y0,x1,y1,w,g=22,n=44,o=4):
    L=np.hypot(x1-x0,y1-y0); Z=lambda q:along2(x0,y0,x1,y1,q); b=P(p,Z([(0,-w),(L-w*2.2,-w),(L,0),(L-w*2.2,w),(0,w)])); lo=P(p,Z([(0,0),(L,0),(L-w*2.2,w),(0,w)])); put(p,grow(b,o),INK); put(p,b,S3); put(p,lo,S2); put(p,b&~shift(b,2,2),W); put(p,P(p,Z([(4,-1.2),(L*.78,-.6),(L*.78,.6),(4,1.2)])),S1)
    h=P(p,Z([(0,-w*.5),(0,w*.5),(-n,w*.5),(-n,-w*.5)])); c=P(p,Z([(-w*.5,-g),(w*.7,-g),(w*.4,0),(w*.7,g),(-w*.5,g)])); q=np.hypot(p.X-Z([(-n,0)])[0][0],p.Y-Z([(-n,0)])[0][1])<w*.85; put(p,grow(h|c|q,o),INK); put(p,h,B0); put(p,c|q,B2); put(p,(c|q)&~shift(c|q,2,2),B3)
def bg(p,cx,cy,cols,r=190): grad(p,np.ones(p.X.shape,bool),np.clip(1.1-np.hypot(p.X-cx,p.Y-cy)/r,0,.99),cols,1.)
def halo2(p,cx,cy,r):
    for d,a,b in((22,F1,I1),(14,F2,I2),(7,F3,I3)): m=disc(p,cx,cy,r+d); put(p,m&(p.X<cx),a); put(p,m&(p.X>=cx),b)
    put(p,disc(p,cx,cy,r),INK)
def l1(): p=Pic(256,256); bg(p,128,130,[INK,'140c22','241236','3a1a44']); halo2(p,128,128,82); helm(p,128,142,1.12); return p
def l2():   # nothing left of him but the T and the horns: the dead sun looks out of his helm
    p=Pic(256,256); bg(p,128,146,[INK,'160c22','2a1238','4a1840']); halo2(p,128,146,74); helm(p,128,142,1.28,shell=False,o=4); return p
def l3():   # the shield that held
    p=Pic(256,256); t=np.clip((p.X*.8-p.Y*.6+90)/330,0,.99); grad(p,np.ones(p.X.shape,bool),t,[F0,'3a1428','2a1440',I0,'120c28'],1.4); c=disc(p,146,44,132)&~disc(p,128,14,124)&(p.X>120); e=np.hypot(p.X-128,p.Y-14)-124; put(p,grow(c,4),INK); put(p,c,I1); put(p,c&(e<24),I2); put(p,c&(e<8),I3)
    helm(p,84,116,.92); shield(p,128,206,.82,-.1); x,y=176,158; D=np.hypot(p.X-x,p.Y-y); m=(np.abs(D-40)<1.6)&(np.abs(((np.arctan2(p.Y-y,p.X-x)*6/np.pi)%1)-.5)<.34); put(p,m,F3); q=disc(p,x,y,11); put(p,grow(q,2),INK); put(p,q,W); spark(p,x,y,54); return p
def l4():   # face to face across the cut
    p=Pic(256,256); import logos8; a=logos8.cut().a; k=(p.Y-236)+p.X*.86; dn=k>=0; p.a=a; grad(p,dn,np.clip(1.1-np.hypot(p.X-176,p.Y-186)/170,0,.99),[F0,'7a2414',F1,'d85e22']); helm(p,184,184,.86,clip=dn); d=np.abs(k)/1.32; w=5*np.clip(1-np.abs(p.X-140)/170,0,1); put(p,d<w+4,INK); put(p,d<w,W); return p
def l5():   # his arms: the sun put out on his own shield
    p=Pic(256,256); bg(p,128,120,[INK,'140c22','241236','4a1c3a']); sword(p,72,214,196,18,9); sword(p,184,214,60,18,9); shield(p,128,150,1.12); 
    return p
R={'1':('1_aldric_truoc_nhat_thuc',l1),'2':('2_aldric_la_nhat_thuc',l2),'3':('3_tam_khien_chan_dung',l3),'4':('4_aldric_doi_mat_quy',l4),'5':('5_khien_va_kiem',l5)}
if __name__=='__main__': n,f=R[sys.argv[2]]; a=np.clip(f().a,0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/logo_{n}.png')
