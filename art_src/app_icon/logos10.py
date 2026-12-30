"""Aldric once more: stranger pictures, worked in relief, with wear, engraving, cracks and ash."""
import sys
from logos9 import *
ST=('0c0c16','1b1c2c','31344a','525770','7f869c','b2bac8','eef2f4'); BR=('240c10','4c2018','824022','b86830','e2944e','f6c582','fff0d0'); VI=('110920','221436','3c245e','5c3a8a','885ab8','b68ce0','ecd6ff'); FI=('1c060a','4a100e','8c2412','d04e18','f4882e','ffc466','fff2cc')
FULL=np.ones((256,256),bool)
def relief(p,m,R,bev=9,wear=.2,seed=3,dark=.0,o=3,grain=9,cold='7a68f0',amb=.0,eng=None):
    """a plate with a rounded edge lit from the upper left, scratched and pitted, its right edge catching violet"""
    if not m.any(): return m
    d=np.minimum(nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1]/bev,1); h=np.sqrt(1-(1-d)**2)*bev
    if eng is not None: h=h-eng*2.2
    n=fbm(p.X,p.Y,seed,grain); h=nd.gaussian_filter(h,.7)+n*wear*5; gy,gx=np.gradient(h); L=(gx*.55+gy*.62+.55)/np.sqrt(1+gx*gx+gy*gy); ys=np.where(m.any(1))[0]; f=(p.Y-ys[0])/max(1,ys[-1]-ys[0]); t=L*.95+.08+amb-dark-f*.22+(n-.5)*wear*1.2; i=np.clip(np.floor(t*7+D4*.8),0,6).astype(int)
    if o: put(p,grow(m,o,True)&~m,INK)
    p.a[m]=np.stack([c3(c) for c in R])[i][m]; c=m&(gx<-.45); p.a[c]=p.a[c]*.45+c3(cold)*.62; return m
def crack(p,m,x,y,a,l,seed,c=INK,w=1,lit_=None):
    g=np.random.default_rng(seed); im=Image.new('L',(256,256)); d=ImageDraw.Draw(im); Q_=[(x,y,a,l)]
    while Q_:
        x,y,a,l=Q_.pop()
        while l>0:
            s=g.uniform(3,8); X,Y=x+np.cos(a)*s,y+np.sin(a)*s; d.line([(x,y),(X,Y)],fill=255,width=w); x,y=X,Y; a+=g.normal(0,.55); l-=s
            if g.random()<.22 and l>12: Q_.append((x,y,a+g.choice([-1,1])*g.uniform(.6,1.1),l*.55))
    k=(np.array(im)>0)&m; put(p,shift(k,1,1)&m,'fff0d0') if lit_ is None else None; put(p,k,c); return k
def flakes(p,n,fx,fy,seed,cols,big=5.,ang=None):
    g=np.random.default_rng(seed)
    for _ in range(n):
        t=g.random(); x,y=fx(g,t),fy(g,t); r=big*(1-t)**1.2*g.uniform(.5,1.1)+.8; a=g.uniform(0,6.28) if ang is None else ang+g.normal(0,.5); q=P(p,[(x+np.cos(a+u)*r*v,y+np.sin(a+u)*r*v) for u,v in((0,1.5),(1.7,.7),(3.1,1.),(4.7,.6))]); put(p,grow(q,1)&~q,INK) if r>2 else None; put(p,q,cols[int(g.integers(len(cols)))]); put(p,q&~shift(q,1,1),cols[-1])
HO=[(-36,-14),(-58,-20),(-78,-42),(-82,-74),(-68,-106),(-64,-76),(-54,-56),(-34,-46)]; SH=[(-46,-6),(-43,-40),(-26,-64),(0,-73),(26,-64),(43,-40),(46,-6),(47,34),(36,66),(0,90),(-36,66),(-47,34)]
FR=[(-7,-77),(7,-77),(8,-22),(50,-31),(51,15),(19,19),(15,82),(0,93),(-15,82),(-19,19),(-51,15),(-50,-31),(-8,-22)]; SL=[(-43,-14),(0,-4),(43,-14),(42,3),(9,7),(6,74),(-6,74),(-9,7),(-42,3)]
def ribs(p,cx,cy,k): u,v=(p.X-cx)/k,(p.Y-cy)/k; return ((np.abs(((np.hypot(u*1.1,v+20)/5.5)%1)-.5)<.12)&(np.abs(u)>58)).astype(np.float32)
def horned(p,cx,cy,k,wear=.18):
    a=P(p,tr(HO,cx,cy,k),s=True); b=P(p,tr(mx(HO),cx,cy,k),s=True); e=ribs(p,cx,cy,k); relief(p,a,BR,6,wear,5,eng=e); relief(p,b,VI,6,wear,6,eng=e,amb=.12)
def etch(p,cx,cy,k):
    """engraving on the steel: arcs, rays and a row of small arches"""
    u,v=np.abs(p.X-cx)/k,(p.Y-cy)/k; a=np.abs(np.hypot(u-24,v+34)-11)<.8; b=np.abs(np.hypot(u-24,v+34)-6)<.7; c=(np.abs(v-24)<.8)|(np.abs(v-60)<.8); w=((u-14)%9)-4.5; d=(np.abs(np.hypot(w,v-36)-3.6)<.8)&(v<36)|(np.abs(np.abs(w)-3.6)<.7)&(v>=36)&(v<54); return ((a|b|c|d)&(u>12)).astype(np.float32)
def eyesl(p,cx,cy,k,cl=(F3,I3),clip=FULL):
    for s,c in((-1,cl[0]),(1,cl[1])):
        e=P(p,tr([(s*12,-1),(s*34,-9),(s*31,-1),(s*20,2)],cx,cy,k))&clip; p.glow(e*1.,[c,c],(2,7),(.55,.35)) if e.any() else None; put(p,e,c); put(p,e&shift(e,0,2),W)
def corona(p,cx,cy,r,seed=3,k=1.):
    A=np.arctan2(p.Y-cy,p.X-cx); D=np.hypot(p.X-cx,p.Y-cy); g=np.random.default_rng(seed); n=g.random(90); t=(A/(2*np.pi)*90)%90; i=np.floor(t).astype(int)%90; f=np.abs((t%1)-.5)*2; L=(6+34*n[i]**2)*(1-f)**.8*k; warm=p.X<cx
    for z,a,b in((1.,F1,I1),(.6,F2,I2),(.3,F3,I3)): m=(D>=r)&(D<r+3+L*z); put(p,m&warm,a); put(p,m&~warm,b)
    m=(D>=r)&(D<r+2.4); put(p,m,W); put(p,D<r,INK)
def dust(p,n,seed,cols):
    g=np.random.default_rng(seed)
    for _ in range(n): x,y=int(g.integers(256)),int(g.integers(256)); p.a[y,x:x+int(g.integers(1,3))]=c3(cols[int(g.integers(len(cols)))])
# 1 half of him is ash, and the dead sun was inside
def l1():
    p=Pic(256,256); bg(p,150,130,['08060e','100a1a','1c1030','2e1646','3e1c50'],180); dust(p,60,3,('4a2a70','7a3a3a')); cx,cy,k=120,146,1.24; horned(p,cx,cy,k); sh=P(p,tr(SH,cx,cy,k),s=True); fr=P(p,tr(FR,cx,cy,k)); sl=P(p,tr(SL,cx,cy,k)); n=fbm(p.X,p.Y,12,26); gone=(p.X-cx)/k+ (n-.5)*64>10
    X,Y=cx+27,cy+6; al=sh|fr; put(p,grow(al,3)&~al,INK); relief(p,sh&~gone,ST,10,.2,4,eng=etch(p,cx,cy,k)); put(p,al&gone,INK); D=np.hypot(p.X-X,p.Y-Y); r=27; q=al&gone; A=np.arctan2(p.Y-Y,p.X-X); ry=7+9*np.abs(np.sin(A*7+n*5)); put(p,q&(D<r+ry*1.5),I0); put(p,q&(D<r+ry),I1); put(p,q&(D<r+ry*.6),I2); put(p,q&(D<r+3.4),W); put(p,q&(D<r),INK); put(p,q&(D>r+18)&(np.abs(n-.5)<.03),I1)
    relief(p,fr&~gone,BR,5,.22,8,o=2); put(p,sl&~gone,INK); e=grow(al&gone,2)&al&~gone; put(p,e,F3); eyesl(p,cx,cy,k,clip=~gone); crack(p,sh&~gone&~fr,cx-40,cy-60,1.2,60,4); crack(p,fr&~gone&~sl,cx-30,cy-26,.4,40,7)
    flakes(p,120,lambda g,t:cx+50+t*92+g.normal(0,9),lambda g,t:cy-24-t*70+g.normal(0,44),5,(VI[2],VI[3],VI[4],ST[3],VI[5]),5.); flakes(p,16,lambda g,t:cx+22+t*30,lambda g,t:cy-60+g.normal(0,12),9,(BR[3],BR[4],ST[3],ST[4]),6.); return p
# 2 the slit of the helm is a gate; someone stands in it
def l2():
    p=Pic(256,256); bg(p,128,120,['06050a','0c0914','160e22','201430'],190); cx,cy,k=128,144,1.3; horned(p,cx,cy+2,k*.99); sh=P(p,tr(SH,cx,cy,k),s=True); relief(p,sh,ST,14,.18,4,dark=.12,eng=etch(p,cx,cy,k)); fr=P(p,tr([(-7,-77),(7,-77),(8,-26),(51,-36),(52,20),(25,24),(23,82),(0,96),(-23,82),(-25,24),(-52,20),(-51,-36),(-8,-26)],cx,cy,k)); relief(p,fr,BR,5,.22,8,o=3); g=P(p,tr([(-44,-20),(0,-10),(44,-20),(44,11),(17,14),(16,80),(0,88),(-16,80),(-17,14),(-44,11)],cx,cy,k)); put(p,grow(g,2),INK)
    X,Y=cx,cy+8; D=np.hypot(p.X-X,p.Y-Y); n=fbm(p.X,p.Y,6,22); t=1.12-D/120+(n-.5)*.35; q=Pic(256,256); grad(q,FULL,np.clip(t,0,.99),FI,1.); corona(q,X,Y,13,4,.45); hz=cy+50*k; rd=np.random.default_rng(3)
    for s in(-1,1):
        for x,w,h in((26,7,16),(38,6,24),(50,8,18),(60,7,28)): m=P(q,[(cx+s*x-w/2,Y+30),(cx+s*x-w/2,Y+8-h),(cx+s*x,Y+2-h),(cx+s*x+w/2,Y+8-h),(cx+s*x+w/2,Y+30)]); put(q,m,'2a0a10' if x%4 else INK)
    put(q,(q.Y>hz),'2a0a10'); ro=(q.Y>hz)&(np.abs(q.X-cx)<3+(q.Y-hz)*.5); put(q,ro,F2); put(q,ro&(np.floor((q.Y-hz)/4)%2==0),F1)
    f=hz+10; kn=P(q,[(cx-7,f),(cx-6,f-13),(cx-8,f-21),(cx-4,f-25),(cx-4,f-30),(cx-6,f-35),(cx-3,f-32),(cx+3,f-32),(cx+6,f-35),(cx+4,f-30),(cx+4,f-25),(cx+8,f-21),(cx+6,f-13),(cx+7,f),(cx+2,f),(cx,f-10),(cx-2,f)])|P(q,[(cx+8,f-22),(cx+10,f-22),(cx+11,f+1),(cx+9,f+1)])|P(q,[(cx+6,f-20),(cx+13,f-20),(cx+13,f-18),(cx+6,f-18)]); put(q,kn,INK); put(q,kn&~shift(kn,0,1),F3); p.a[g]=q.a[g]; put(p,g&~shift(g,2,2),'2a0a10'); crack(p,sh&~fr,cx-46,cy-70,1.,60,14); crack(p,sh&~fr,cx+50,cy+30,2.2,60,5); p.glow(g*1.,['f4882e','8c2412'],(4,14),(.12,.2)); return p
# 3 his dead stand round him: a sun whose rays are their swords
def l3():
    p=Pic(256,256); bg(p,128,128,['08060e','140a1c','2a1030','4a1838','6e2430'],175); cx,cy=128,128
    for ring_,(N,r0,r1,w,off) in enumerate(((20,60,126,4.2,.5),(20,58,112,5.4,0))):
        for i in range(N):
            a=2*np.pi*(i+off)/N-np.pi/2; ux,uy=np.cos(a),np.sin(a); z=lambda q:[(cx+ux*d-uy*s,cy+uy*d+ux*s) for d,s in q]; b=P(p,z([(r0,-w*.8),(r1-10,-w),(r1,0),(r1-10,w),(r0,w*.8)])); h=P(p,z([(r0,0),(r1,0),(r1-10,w),(r0,w*.8)])); put(p,grow(b,2),INK); C=(FI if ux<0 else VI); s=0 if ring_ else -2; put(p,b,C[5+s]); put(p,h,C[3+s]); put(p,P(p,z([(r0,-.7),(r1-14,-.5),(r1-14,.5),(r0,.7)])),C[1]); g=P(p,z([(r0+12,-w*2.1),(r0+16,-w*2.1),(r0+15,0),(r0+16,w*2.1),(r0+12,w*2.1)])); put(p,g,C[4+s]) if ring_ else None
    corona(p,cx,cy,64,5,.35); D=np.hypot(p.X-cx,p.Y-cy); n=fbm(p.X,p.Y,9,18); put(p,(D<60)&(np.abs(n-.5)<.018),'3a1830'); put(p,(np.abs(D-54)<.8),'3a2450'); w=((np.arctan2(p.Y-cy,p.X-cx)*24/np.pi)%2)<.35; put(p,(D>48)&(D<54)&w,'3a2450')
    k=.8; Y=cy-2; horned(p,cx,Y+6,k*.92); fr=P(p,tr(FR,cx,Y,k)); relief(p,fr,BR,4,.25,8,o=3); sl=P(p,tr(SL,cx,Y,k)); put(p,sl,INK); eyesl(p,cx,Y,k); return p
# 4 the helm is a sword: grip, guard and blade in the place of the T
def l4():
    p=Pic(256,256); bg(p,128,96,['07060c','100a1a','20102e','3a163c','5a2038'],190); cx=128; corona(p,cx,92,62,8,1.); D=np.hypot(p.X-cx,p.Y-92); n=fbm(p.X,p.Y,9,20); put(p,(D<58)&(np.abs(n-.5)<.016),'32162c'); k=1.; horned(p,cx,112,k,.2)
    for s in(-1,1):
        q=[(s*13,96),(s*56,84),(s*58,122),(s*50,158),(s*34,186),(s*15,206)]; m=P(p,[(cx+x,y) for x,y in q]); relief(p,m,ST,9,.2,4+s,eng=((np.abs(((p.X-cx)*s+p.Y*.5)%11-5.5)<.7)&(p.Y>126)).astype(np.float32),dark=.05 if s<0 else .16)
        for i in range(4): put(p,disc(p,cx+s*(46-i*5),128+i*17,2.4),INK); put(p,disc(p,cx+s*(46-i*5)-.7,127+i*17,1.2),BR[5])
        crack(p,m,cx+s*44,112,1.8 if s>0 else 1.3,50,9+s)
    b=P(p,[(cx-12,92),(cx+12,92),(cx+11,212),(cx,250),(cx-11,212)]); relief(p,b,ST,12,.1,5,amb=.2); put(p,b&(np.abs(p.X-cx)<2)&(p.Y<214),ST[1]); g=np.random.default_rng(6)
    for i in range(6):
        y=122+i*16; c='ffb45a'; q=np.zeros((256,256),bool)
        for dx,dy in((0,0),(-1,-3),(1,3),(g.choice([-3,3]),g.choice([-2,2])),(g.choice([-2,2]),0),(0,-3)): q[int(y+dy):int(y+dy)+1,int(cx+dx-1):int(cx+dx+1)]=True
        put(p,grow(q,1)&b,'5a1c14'); put(p,q&b,c)
    gd=P(p,[(cx-66,74),(cx-52,72),(cx,86),(cx+52,72),(cx+66,74),(cx+64,96),(cx+50,94),(cx,106),(cx-50,94),(cx-64,96)]); relief(p,gd,BR,6,.22,3,eng=(np.abs(((p.X-cx)%10)-5)<.8)*(np.abs(p.X-cx)<60)*(np.abs(p.X-cx)>16)*1.); h=P(p,[(cx-7,30),(cx+7,30),(cx+7,82),(cx-7,82)]); relief(p,h,VI,6,.1,3,eng=(np.abs(((p.Y+(p.X-cx)*.8)%8)-4)<1.1)*1.); pm=disc(p,cx,24,12); relief(p,pm,BR,8,.15,4); put(p,disc(p,cx,24,5.5),INK); put(p,disc(p,cx,24,3.4),'ff5a2a')
    for s,c in((-1,F3),(1,I3)): e=P(p,[(cx+s*17,114),(cx+s*44,104),(cx+s*40,115),(cx+s*26,120)]); put(p,grow(e,3),INK); p.glow(e*1.,[c,c],(2,8),(.6,.4)); put(p,e,c); put(p,e&shift(e,0,3),W)
    return p
# 5 the shield is the wall, the night and the men behind it
def l5():
    p=Pic(256,256); bg(p,128,120,['07060c','100a1a','1e1230','34184a'],185); dust(p,70,8,('4a2a70','7a3a3a','2e1c4a')); cx,cy,k=128,122,1.66; q=[(-50,-58),(-26,-64),(0,-62),(26,-64),(50,-58),(52,-10),(40,30),(20,58),(0,76),(-20,58),(-40,30),(-52,-10)]; m=P(p,tr(q,cx,cy,k),s=True); n=P(p,tr([(x*.85,y*.86) for x,y in q],cx,cy,k),s=True); relief(p,m,BR,8,.22,5,o=4)
    g=Pic(256,256); t=1.1-np.hypot(p.X-cx,(p.Y-82))/140+(fbm(p.X,p.Y,6,30)-.5)*.3; grad(g,FULL,np.clip(t,0,.99),('0e081a','1e1032','3a1c58','6a2c5c','b04a3a','ee8a3a'),1.); corona(g,cx,82,30,4,.7); r=np.random.default_rng(5)
    for j,(y,c,e) in enumerate(((146,VI[3],VI[5]),(164,VI[1],VI[4]),(190,INK,F2))):
        s=13+j*6
        for i in range(-7,8):
            x=cx+i*s*1.25+(j%2)*s*.6; h=P(g,[(x-s*.42,y+60),(x-s*.42,y+s*.35),(x-s*.3,y),(x-s*.5,y-s*.45),(x-s*.2,y-s*.2),(x,y-s*.3),(x+s*.2,y-s*.2),(x+s*.5,y-s*.45),(x+s*.3,y),(x+s*.42,y+s*.35),(x+s*.42,y+60)]); l=P(g,[(x+s*.6,y+50),(x+s*.6,y-s*1.5),(x+s*.6+1.2,y-s*2.),(x+s*.6+2.4,y-s*1.5),(x+s*.6+2.4,y+50)]); z=h|l; put(g,grow(z,1),INK); put(g,z,c); put(g,z&~shift(z,1,1),e)
            if j: put(g,(np.abs(g.X-x)<s*.22)&(np.abs(g.Y-y-s*.06)<.9),F3 if j==2 else I3)
    p.a[n]=g.a[n]; put(p,grow(n,2)&~n,INK); put(p,n&~shift(n,2,2),INK)
    for x,y in((-46,-54),(46,-54),(-48,-8),(48,-8),(-24,49),(24,49),(0,69),(0,-59)): put(p,disc(p,cx+x*k,cy+y*k,4.4),INK); put(p,disc(p,cx+x*k,cy+y*k,3.2),BR[4]); put(p,disc(p,cx+x*k-1,cy+y*k-1,1.4),BR[6])
    a=crack(p,n,cx+72,cy-88,2.5,80,23,c=W,w=2,lit_=1); p.glow(a*1.,['ffb45a','d04e18'],(1.5,6),(.5,.45)); put(p,a,W); return p
R={'1':('1_nua_nguoi_nua_tro',l1),'2':('2_canh_cong_trong_mu',l2),'3':('3_mat_troi_bang_kiem',l3),'4':('4_mu_giap_la_thanh_kiem',l4),'5':('5_tam_khien_ca_dao_quan',l5)}
if __name__=='__main__': n,f=R[sys.argv[2]]; a=np.clip(f().a,0,1); Image.fromarray((a*255).astype(np.uint8)).resize((512,512),0).save(f'{sys.argv[1]}/logo_{n}.png')
