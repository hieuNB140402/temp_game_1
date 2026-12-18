import pickle, colorsys, numpy as np
from PIL import Image
d=pickle.load(open('ui.pkl','rb'))
b,sz=d['chest']; im=np.asarray(Image.frombytes('RGBA',sz,b)).astype(float)
rgb=im[...,:3]/255; mx=rgb.max(2); mn=rgb.min(2); sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
lum=rgb@[0.299,0.587,0.114]
metal=(sat<0.30)&(lum>0.04)&(im[...,3]>0)
dark=np.array([0.20,0.10,0.03]); mid=np.array([0.93,0.66,0.16]); hi=np.array([1.0,0.93,0.55])
t=np.clip((lum-0.04)/0.8,0,1)[...,None]
gold=np.where(t<0.5, dark+(mid-dark)*(t/0.5), mid+(hi-mid)*((t-0.5)/0.5))
rgb2=np.where(metal[...,None],gold,rgb)
out=np.dstack([rgb2*255,im[...,3]]).clip(0,255).astype(np.uint8)
o=Image.fromarray(out,'RGBA'); d['chest_gold']=(o.tobytes(),o.size)
pickle.dump(d,open('ui.pkl','wb'))
g=Image.new('RGBA',(sz[0]*6+10,sz[1]*3),(40,40,40,255))
g.alpha_composite(Image.frombytes('RGBA',sz,b).resize((sz[0]*3,sz[1]*3),Image.NEAREST)); g.alpha_composite(o.resize((sz[0]*3,sz[1]*3),Image.NEAREST),(sz[0]*3+10,0)); g.save('cg2.png')
