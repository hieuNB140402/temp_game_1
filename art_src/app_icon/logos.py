import sys,numpy as np
from px import *
OUT=sys.argv[1]; N=128; X,Y=grid(N,N); rng=np.random.default_rng(5)
def rays(cx,cy,r0,amp,seed,n=44,sharp=2.2):
    """a crown of flames: how far it reaches at each angle"""
    g=np.random.default_rng(seed); a=np.arctan2(Y-cy,X-cx)/(2*np.pi)*n%n; L=(g.random(n)**1.6)*amp+amp*.18
    i=np.floor(a).astype(int)%n; f=a%1; j=(i+1)%n
    return r0+np.maximum(L[i]*(1-f)**sharp,L[j]*f**sharp)
def sword(cx,y0,y1,w,guard=15,grip=17,flip=False):
    """point down (or up) sword -> masks: light side, dark side, fuller, guard, grip, pommel, whole"""
    s=1 if not flip else -1; Yt=lambda y:y
    tip,base=(y1,y0) if not flip else (y0,y1); k=w*1.9
    l=poly(N,N,[(cx-w,base),(cx,base),(cx,tip),(cx-w*.86,tip-s*k)]); r=poly(N,N,[(cx,base),(cx+w,base),(cx+w*.86,tip-s*k),(cx,tip)])&~l
    fu=poly(N,N,[(cx-.9,base),(cx+.9,base),(cx+.5,tip-s*k*2.0),(cx-.5,tip-s*k*2.0)])
    g=poly(N,N,[(cx-guard,base-s*7),(cx-guard+3,base-s*1),(cx-w-1,base+s*1),(cx+w+1,base+s*1),(cx+guard-3,base-s*1),(cx+guard,base-s*7),(cx+guard-5,base-s*5),(cx+w,base-s*4.4),(cx-w,base-s*4.4),(cx-guard+5,base-s*5)])
    h=poly(N,N,[(cx-2,base-s*4),(cx+2,base-s*4),(cx+2,base-s*(4+grip)),(cx-2,base-s*(4+grip))])
    py=base-s*(7+grip); p=np.abs(X-cx)+np.abs(Y-py)<=5
    return l,r,fu,g,h,p
def draw_sword(im,q,steel=('f6ecd8','8f8894','c9bfb8'),gold=('e8a840','8a4a1c'),line='0b070b',edge=1):
    l,r,fu,g,h,p=q; whole=l|r|g|h|p; put(im,grow(whole,edge),line)
    put(im,l,steel[0]); put(im,r,steel[1]); put(im,fu,steel[2]); put(im,h,'5a2026'); put(im,h&((Y+X)%4<1.2),gold[1])
    for m in(g,p): put(im,m,gold[0]); put(im,m&~shift(m,0,-1),gold[1])
    return whole
# 1 the cloven sun -------------------------------------------------------------
def cloven():
    cx,cy=64,66; im=ramp(np.clip(1.15-np.hypot(X-cx,Y-cy)/84,0,1),['12060a','260a10','45101a','6d1620'])
    half=X<cx; ox,oy=5,5; D=np.where(half,np.hypot(X-cx+ox,Y-cy+oy),np.hypot(X-cx-ox,Y-cy-oy)); r=38
    C=np.where(half,rays(cx-ox,cy-oy,r+1,20,3),rays(cx+ox,cy+oy,r+1,20,8)); fl=D<C
    im[fl]=ramp((C-D)/np.maximum(C-r,1),['8e1b1c','c8371d','ee7a22','ffc65a','fff0c0'],.8)[fl]
    lim=np.where(half,X<cx-4.6,X>cx+4.6); dk=(D<r)&lim; put(im,D<r,ramp(1-np.abs(X-cx)/9,['c8371d','ffb040','fff4cc'])); put(im,dk,'0a0508')
    draw_sword(im,sword(cx,38,122,5.2,17,14)); return im
# 2 the cut letter --------------------------------------------------------------
def letter():
    F=lambda *p:poly(N,N,*p)
    stem=F([(30,20),(37,14),(50,14),(50,106),(43,116),(30,106)])
    top=F([(22,22),(32,12),(74,12),(92,28),(92,46),(76,62),(48,62),(48,22)])&~F([(56,24),(69,24),(76,31),(76,43),(67,51),(56,51)])
    low=F([(48,54),(80,54),(101,72),(101,96),(80,114),(22,114),(32,102),(48,102)])&~F([(56,66),(75,66),(84,74),(84,92),(73,101),(56,101)])
    spur=F([(22,22),(32,12),(40,12),(40,30)])|F([(18,60),(30,54),(30,70)])
    M=shift(stem|top|low|spur,3,1); line=lambda:Y-(84-X*.36)
    im=ramp(np.clip(.95-np.hypot(X-64,Y-64)/92,0,1),['5a0f16','8c1720','b3202a']); q=line()
    up=shift(M&(q<-1.5),4,-3); dn=shift(M&(q>1.5),-4,3); A=up|dn
    put(im,shift(grow(A),4,4),'3a090f'); put(im,grow(A,2),'14060a'); put(im,A,'f3e3c3')
    put(im,A&~shift(A,-3,-3),'c0986a'); put(im,A&~shift(A,1,1),'fffaf0')
    s=np.abs(q); reach=np.clip(1-np.abs(X-64)/63,0,1)**.7; put(im,s<reach*4+.4,'14060a'); put(im,s<reach*2.4,'ffffff')
    for x,y in((112,34),(117,42),(8,92),(13,101),(116,28),(19,97)): put(im,(np.abs(X-x)+np.abs(Y-y))<2.1,'f3e3c3')
    return im
# 3 the helm --------------------------------------------------------------------
def helm():
    cx=64; d=np.hypot(X-cx,Y-58); C=rays(cx,58,49,13,21,60)
    im=ramp(np.clip(1.1-d/92,0,1),['08070d','11101c','1d1a30','2b2546']); fl=d<C
    L=X<cx; put(im,fl&L,ramp((C-d)/14,['a33a18','e8882a','ffd070'])); put(im,fl&~L,ramp((C-d)/14,['4a4290','8f86d8','dcd8ff'])); put(im,d<46,'08070d')
    mir=lambda p:[(2*cx-a,b) for a,b in p]
    P=lambda p:poly(N,N,p,mir(p))
    horn=P([(41,50),(33,45),(24,33),(21,17),(26,7),(29,21),(36,32),(46,38)])
    dome=P([(64,20),(52,24),(43,34),(40,50),(40,72),(45,90),(56,108),(64,116)])
    brow=P([(64,50),(60,52),(38,46),(37,53),(58,63),(64,61)]); nose=P([(64,50),(61,56),(60.5,84),(64,90)])
    eye=P([(59,64),(42,56.5),(42,61),(47,67),(59,70)]); cheek=P([(59,72),(44,69),(44,88),(56,106),(60,108)]); crest=P([(64,14),(61.6,20),(61,50),(64,50)])
    body=horn|dome|brow; put(im,grow(body,2),'08070d')
    v=1-np.abs(X-cx)/40-(Y-20)/210; warm=['3a1a18','7a3420','c06a34','f0ae62','ffe2a0']; cold=['1a1a34','34345e','5f5f98','9a9ccc','e2e4ff']
    def two(m,v,k=1.): put(im,m&L,ramp(v,warm,k)); put(im,m&~L,ramp(v,cold,k))
    two(horn,(np.abs(X-cx)-16)/30*.7+(50-Y)/90,.7); two(dome,v*.62-.02,.7); two(cheek,v*.95,.7)
    put(im,cheek&~shift(cheek,0,1)&~shift(cheek,1,0),'08070d'); put(im,eye,'08070d')
    for k in range(4): put(im,cheek&(np.abs(X-cx)>6.5+k*3)&(np.abs(X-cx)<8+k*3)&(Y>80+k*1.5)&(Y<99-k*3.6),'08070d')
    put(im,grow(brow|nose|crest)&dome,'08070d'); two(brow,np.where(Y<55+.0*X,.98,.7),.3); two(nose|crest,np.where(np.abs(X-cx)<1.6,1.,.72),0.)
    g=P([(58,65.4),(47,61),(48,64),(58,67.6)]); put(im,g&L,'fff2c0'); put(im,g&~L,'ffffff')
    return im
# 4 the pulse --------------------------------------------------------------------
def pulse():
    im=ramp(np.clip(1.05-np.hypot(X-64,Y-60)/105+rng.normal(0,.035,(N,N)),0,1),['b79b72','d3bb90','e9d8b4','f1e4c8'],.9); ink='160c10'; cx=66
    def seg(ps,w):
        im2=Image.new('L',(N*SS,N*SS)); dr=ImageDraw.Draw(im2); q=[(a*SS,b*SS) for a,b in ps]; dr.line(q,fill=255,width=int(w*SS))
        return np.array(im2.resize((N,N),Image.BOX))>=128
    base=88
    a=seg([(0,base),(20,base),(26,base-9),(32,base+7),(37,base),(48,base),(53,base+3)],4.2); b=seg([(79,base+3),(83,base),(93,base),(98,base-13),(105,base+11),(110,base),(128,base)],4.2)
    red=poly(N,N,[(cx,3),(cx+30,base),(cx-30,base)]); L=(X-cx)
    halo=(np.hypot(X-cx,Y-46)<33); put(im,halo,'b3202a'); put(im,halo&(np.hypot(X-cx,Y-46)>30.4)&((np.floor(np.arctan2(Y-46,L)*14)%2)<1),'8c1720')
    put(im,a|b,ink); l,r,fu,g,h,p=sword(cx,6,base-3,6.6,17,16,flip=True); w=l|r|g|h|p
    put(im,grow(w,2),'ecdcb8'); put(im,grow(w,1),ink); put(im,l,'fffaf0'); put(im,r,ink); put(im,fu&~r,ink); put(im,g|p,ink); put(im,h,ink); put(im,h&(Y%4<1.1),'ecdcb8'); put(im,(np.abs(X-cx)+np.abs(Y-(base+20))<2.2),'b3202a')
    return im
# 5 sun and moon ------------------------------------------------------------------
def twin():
    c=64; u=((X-c)+(Y-c))/2**.5; v=((X-c)-(Y-c))/2**.5   # v along the blade (to the upper right), u across it
    im=ramp(np.clip(1.05-np.hypot(X-c,Y-c)/96,0,1),['0c1220','152036','22304e'])
    st=rng.random((N,N))<.006; put(im,st,'7f8fb8'); o=5.5
    du=np.where(u<0,u+o,u-o); D=np.hypot(du,v); side=u<0; r=43; C=rays(c-o*.7,c-o*.7,r,16,31,36,2.6)
    s=side&(u<-o); put(im,s&(D<C)&(D>=r),ramp((C-D)/9,['b0381c','f08a2c','ffd36a'],.5)); put(im,s&(D<r),ramp(1.05-D/r*.75+(-u)/160,['d0561e','f29a30','ffcf62','fff1bc'],.7))
    m=(~side)&(u>o); put(im,m&(D<r+2.5)&(D>r+1),'5a68a8'); sh=np.hypot(u-o-12,v+13)<r*.86; put(im,m&(D<r),ramp(.95-D/r*.35,['8a94c8','c4cbee','f4f6ff'],.7)); put(im,m&(D<r)&sh,ramp(.5-D/r*.4,['141a30','232c50'],.6))
    for a,b,q in((9,34,3),(16,-30,3.5),(24,28,2.4)): put(im,m&(D<r)&~sh&(np.hypot(u-o-a,v-b)<q),'8a94c8')
    w=np.where(v>38,(60-v)/22*3.6,3.6); bl=(v>-29)&(v<60)&(np.abs(u)<w); gd=(np.abs(v+31)<2.2)&(np.abs(u)<14); gp=(v<-33)&(v>-52)&(np.abs(u)<1.9); pm=np.abs(u)+np.abs(v+55)<4.6; al=bl|gd|gp|pm
    put(im,grow(al,1,True),'080a14'); put(im,bl&(u<0),'fff6dc'); put(im,bl&(u>=0),'98a2d2'); put(im,gd|pm,'d9483a'); put(im,gp,'7a1c26'); put(im,gp&(np.floor(v)%4<1),'d9483a')
    return im
for n,f in(('1_nhat_thuc_che_doi',cloven),('2_chu_B_bi_chem',letter),('3_mu_giap',helm),('4_nhip_kiem',pulse),('5_nhat_nguyet',twin)): save(f(),4,f'{OUT}/logo_{n}.png')
