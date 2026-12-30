"""The Android layers of the mark 3B: its emblem cell for cell on 432 points, and a ground that runs on under any mask."""
import sys
import logo11 as L
from logo11 import *
O=sys.argv[1]; n0=L.dust; real=Image.fromarray
def on(col):
    g=L.grad; L.dust=lambda *a:None; L.grad=lambda p,m,t,c,d=.9: g(p,m,t,[col]*len(c),d)
    try: return np.clip(L.make(True).a,0,1)
    finally: L.grad=g; L.dust=n0
a,b=on('ff00ff'),on('00ff00'); same=np.abs(a-b).max(-1)<.02; same=nd.binary_fill_holes(same); f=np.zeros((432,432,4),np.uint8); f[88:344,88:344,:3]=np.array(Image.open(O+'/logo_3b.png').convert('RGB').resize((256,256),0)); f[88:344,88:344,3]=same*255; f[f[...,3]==0]=0; real(f).save(O+'/app_icon_fg.png')
p=Pic(216,216); y,x=np.mgrid[0:216,0:216]; n=fbm(p.X,p.Y,21,44); D=np.hypot(p.X-108,p.Y-108); A=np.arctan2(p.Y-108,p.X-108); t=np.clip(1.02-D/150+(n-.5)*.5-.1*(np.abs(((A*20/np.pi)%2)-1)),0,.99); d=(np.tile(B4,(54,54))-.5)
def lay(cs): i=np.clip(np.floor(t*5+d*1.1),0,4).astype(int); return np.stack([c3(c) for c in cs])[i]
q=np.where(((.5+(108-p.X)/130+d*.5)>.5)[...,None],lay(['0a060c','170a12','2c0f16','4e1a18','7a2c1c']),lay(['08060e','100a1c','1c1034','2e1a54','46287a'])); real((q*255).astype(np.uint8)).resize((432,432),0).save(O+'/app_icon_bg.png')
full=Image.open(O+'/logo_3b.png').convert('RGB'); full.save(O+'/app_icon_512.png'); full.resize((192,192),Image.LANCZOS).save(O+'/app_icon_192.png')
c=Image.open(O+'/app_icon_bg.png').convert('RGBA'); c.alpha_composite(real(f)); c=c.crop((72,72,360,360)); s=Image.new('RGB',(1000,340),(232,232,236)); x=20
for k in('circle','squircle','round'):
    m=Image.new('L',(1152,1152)); dr=ImageDraw.Draw(m)
    if k=='circle': dr.ellipse((0,0,1151,1151),fill=255)
    else: dr.rounded_rectangle((0,0,1151,1151),440 if k=='squircle' else 240,fill=255)
    m=m.resize((288,288),Image.LANCZOS); s.paste(c.convert('RGB'),(x,20),m); x+=304
s.save(O+'/thu_mat_na.png'); t=Image.new('RGB',(300,340),(28,28,34)); y=20
