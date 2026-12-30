import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
O,X=sys.argv[1:]
f=np.array(Image.open(O+'/app_icon_fg.png')).astype(float); a=f[...,3]>0; l=f[...,:3]@[.3,.5,.2]
l=nd.uniform_filter(l,2); r=nd.maximum_filter(l,1); y,x=np.mgrid[0:432,0:432]; d=np.hypot(x-216,y-216); m=a&(l>62); L,n=nd.label(m); z=nd.sum(m,L,range(1,n+1)); m=np.isin(L,1+np.where(z>14)[0]); m=nd.binary_closing(m,iterations=1)
out=np.zeros((432,432,4),np.uint8); out[...,:3]=255; out[...,3]=m*255; Image.fromarray(out).save(O+'/app_icon_mono.png')
s=Image.new('RGB',(1300,440),(40,60,50)); 
import glob
for i,p in enumerate([O+'/app_icon_mono.png']+sorted(glob.glob(X+'/res/mipmap-xxxhdpi-v4/icon_[bf]*'))+glob.glob(X+'/res/drawable/splash*')):
    q=Image.open(p).convert('RGBA').resize((320,320)); s.paste(q,(i*325,20),q)
s.save(O+'/m.png')
