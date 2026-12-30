"""The chosen mark, worked out: Aldric in the dead sun, its rays the swords of his fallen. a = the bronze T alone, b = the whole helm."""
import sys
from logos10 import *
GLYPH=('101111','110101','011110','111001','101011','010111','111100','100111')
def swords(p,cx,cy):
    g=np.random.default_rng(17); N=20; A0=-np.pi/2
    def z(a): ux,uy=np.cos(a),np.sin(a); return lambda q:[(cx+ux*d-uy*s,cy+uy*d+ux*s) for d,s in q]
    for i in range(N):   # spears in the second rank
        a=A0+2*np.pi*(i+.5)/N; f=z(a); w=np.cos(a)<0; R=FI if w else VI; e=121+g.integers(-4,5); sh=P(p,f([(66,-1.1),(e-20,-1.1),(e-20,1.1),(66,1.1)])); hd=P(p,f([(e-22,-1.6),(e-14,-4.6),(e,0),(e-14,4.6),(e-22,1.6)])); hh=P(p,f([(e-22,0),(e,0),(e-14,4.6),(e-22,1.6)])); put(p,grow(sh|hd,2),INK); put(p,sh,R[2]); put(p,hd,R[3]); put(p,hh,R[2]); put(p,P(p,f([(e-24,-2.6),(e-21,-2.6),(e-21,2.6),(e-24,2.6)])),R[4])
    for i in range(N):   # the swords, no two alike
        a=A0+2*np.pi*i/N; f=z(a); w=np.cos(a)<1e-6 if i else True; e=126 if i%5==0 else 118+g.integers(-3,4); W_=5.4 if i%5==0 else 4.7; t=9
        l=[(80,-W_),(e-t,-W_*.86),(e,0)]; r=[(e-t,W_*.86),(80,W_)]
        if i%5==3: l=[(80,-W_),(e-16,-W_*.9),(e-9,-1.5)]; r=[(e-15,.5),(e-19,W_*.9),(80,W_)]       # broken off
        m=P(p,f(l+r)); d=P(p,f([(80,0),(e,0),(e-t,W_*.86),(80,W_)]))&m; S_=('ffc466','fff2cc','d04e18','8c2412','4a100e') if w else('b68ce0','f4e8ff','7a54c0','4a2f86','2a1a52')
        put(p,grow(m,3),INK); put(p,m,S_[0]); put(p,d,S_[2]); ed=m&~grow(~m,1); k=((p.X-cx)*np.cos(a)+(p.Y-cy)*np.sin(a)); s=(-(p.X-cx)*np.sin(a)+(p.Y-cy)*np.cos(a)); put(p,m&(s<-W_*.5),S_[1]); put(p,m&(np.abs(s)<.75)&(k<e-15),S_[4]); q=m&(((k*1.+i*7)%19)<1.6)&(s>W_*.35); put(p,q,INK); q=m&(((k+i*11)%23)<1.4)&(s<-W_*.45); put(p,q,S_[3]); put(p,m&(k<88)&(np.abs(s)<2.2)&(k>83),S_[3])
        gd=P(p,f([(75,-10.5),(80.5,-9),(80,0),(80.5,9),(75,10.5),(76.5,0)])); put(p,grow(gd,2),INK); B=BR if w else VI; put(p,gd,B[4]); put(p,gd&~shift(gd,1,1),B[6]); put(p,gd&~shift(gd,-1,-1),B[2])
        gr=P(p,f([(62,-2.4),(76,-2.4),(76,2.4),(62,2.4)])); put(p,grow(gr,1),INK); put(p,gr,B[2]); put(p,gr&((k+s*.7)%4<1.6),B[4])
def band(p,cx,cy,r0,r1):
    D=np.hypot(p.X-cx,p.Y-cy); A=np.arctan2(p.Y-cy,p.X-cx); L=p.X<cx; m=(D>r0)&(D<r1); put(p,(D>r0-3)&(D<r1+3),INK); h=np.clip((D-r0)/(r1-r0),0,1); hz=np.cos((A+np.pi*.75)); n=fbm(p.X,p.Y,31,9); t=.5+.32*hz*np.where(h>.5,1,-1)*np.abs(h-.5)*2+.18*hz+(n-.5)*.5; i=np.clip(np.floor(t*7+D4*.8),1,5).astype(int); a=np.stack([c3(c) for c in BR])[i]; b=np.stack([c3(c) for c in VI])[i]; p.a[m]=np.where(L[...,None],a,b)[m]; put(p,m&(D>r1-1.2),W if 0 else 'fff0d0'); put(p,m&(D>r1-1.2)&~L,'ecd6ff'); put(p,m&(D<r0+1.2),INK)
    M=32; K=[((-2,-3,-2,3),(-2,-3,2,-1),(2,-1,-2,1)),((-2,-3,-2,3),(2,-3,2,3),(-2,-1,2,1)),((0,-3,0,3),(0,-3,2.4,-.6),(0,-3,-2.4,-.6)),((-2,3,-2,-3),(-2,-3,2,-1.4),(-2,0,2,1.6)),((-2,-3,2,3),(2,-3,-2,3)),((0,-3,0,3),(-2,-1,2,1)),((-2,3,0,-3),(0,-3,2,3)),((-2,-3,2,0),(2,0,-2,3))]
    im=Image.new('L',(1024,1024)); d=ImageDraw.Draw(im); rm=(r0+r1)/2
    for j in range(M):
        a=2*np.pi*(j+.5)/M; f=lambda u,v:((cx+np.cos(a)*(rm-v)-np.sin(a)*u)*4,(cy+np.sin(a)*(rm-v)+np.cos(a)*u)*4)
        for x0,y0,x1,y1 in K[(j*5+j//8)%8]: d.line([f(x0,y0),f(x1,y1)],fill=255,width=5)
    g=np.array(im.resize((256,256),Image.BOX))>92; put(p,shift(g,1,1)&m&L,'ffd89a'); put(p,shift(g,1,1)&m&~L,'cfaef0'); put(p,g&m&L,'35100c'); put(p,g&m&~L,'170b2a')
    for j in range(4):
        a=np.pi/4+j*np.pi/2; q=disc(p,cx+np.cos(a)*(r0+r1)/2,cy+np.sin(a)*(r0+r1)/2,5.2); relief(p,q,BR if np.cos(a)<0 else VI,4,.05,3,o=2); put(p,disc(p,cx+np.cos(a)*(r0+r1)/2,cy+np.sin(a)*(r0+r1)/2,2.4),'ff5a2a' if np.cos(a)<0 else 'a894ff')
def make(full):
    p=Pic(256,256); cx,cy=128,128; n=fbm(p.X,p.Y,21,44); D=np.hypot(p.X-cx,p.Y-cy); A=np.arctan2(p.Y-cy,p.X-cx); t=1.02-D/200+(n-.5)*.5-.10*(np.abs(((A*20/np.pi)%2)-1)); warm=np.clip(.5+(cx-p.X)/150,0,1); a=Pic(256,256); b=Pic(256,256); grad(a,FULL,np.clip(t,0,.99),['0a060c','170a12','2c0f16','4e1a18','7a2c1c'],1.1); grad(b,FULL,np.clip(t,0,.99),['08060e','100a1c','1c1034','2e1a54','46287a'],1.1); z=(warm+D4*.5>.5); p.a=np.where(z[...,None],a.a,b.a); dust(p,50,4,('7a3a2a','4a2a70','2e1c4a'))
    swords(p,cx,cy)
    r=52; A2=np.random.default_rng(5).random(72); ti=(A/(2*np.pi)*72)%72; i=np.floor(ti).astype(int)%72; f=np.abs((ti%1)-.5)*2
    band(p,cx,cy,57,69); put(p,D<57,INK); L=(2+9*A2[i]**1.5)*(1-f)**.7; 
    for s,c0,c1 in((1.,F1,I1),(.65,F2,I2),(.3,F3,I3)): m=(D<56.5)&(D>56.5-3-L*s); put(p,m&(p.X<cx),c0); put(p,m&(p.X>=cx),c1)
    n2=fbm(p.X,p.Y,9,17); q=(D<46); put(p,q&(np.abs(n2-.5)<.022),'4a1a1c'); put(p,q&(np.abs(n2-.5)<.022)&(p.X>cx),'32205e'); put(p,q&(np.abs(n2-.5)<.008),'e8601e'); put(p,q&(np.abs(n2-.5)<.008)&(p.X>cx),'8a72ec')
    flakes(p,40,lambda g,t:cx+78+t*46+g.normal(0,8),lambda g,t:cy-46-t*66+g.normal(0,14),5,(VI[3],VI[4],VI[5]),3.); flakes(p,26,lambda g,t:cx-78-t*46+g.normal(0,8),lambda g,t:cy-46-t*66+g.normal(0,14),8,('d04e18','f4882e','ffc466'),2.6)
    k=.9; Y=cy+1; horned(p,cx,Y+4,k*.96,.09)
    if full: sh=P(p,tr(SH,cx,Y,k),s=True); relief(p,sh,ST,9,.2,4,eng=etch(p,cx,Y,k),o=3); crack(p,sh,cx+30,Y-40,1.4,40,6); crack(p,sh,cx-34,Y+40,-.9,26,8)
    fr=P(p,tr(FR,cx,Y,k)); u=np.abs(p.X-cx)/k; v=(p.Y-Y)/k; en=((np.abs(u-47)<.8)&(v>-24)&(v<11)|(np.abs(v-(-23-u*.13+6))<.7)&(u>12)&(u<44)*0|(np.abs(u-3.4)<.7)&(v<-26)|((np.abs(u-12.2)<.7)&(v>22)&(v<80))).astype(np.float32); relief(p,fr,BR,5,.25,8,o=3,eng=en*.8); sl=P(p,tr(SL,cx,Y,k)); put(p,grow(sl,1)&fr,BR[1]); put(p,sl,INK)
    for x,y in((-44,-23),(44,-23),(-44,9),(44,9),(0,-66),(0,-32)): put(p,disc(p,cx+x*k,Y+y*k,2.9),INK); put(p,disc(p,cx+x*k,Y+y*k,2.),BR[5]); put(p,disc(p,cx+x*k-.6,Y+y*k-.6,.9),W)
    crack(p,fr&~sl,cx-20,Y-26,.5,24,7); crack(p,fr&~sl,cx+12,Y+40,1.5,30,9); eyesl(p,cx,Y,k)
    return p
if __name__=='__main__': k=sys.argv[2]; a=np.clip(make(k=='b').a,0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/logo_3{k}.png')
