"""The dark set as pixel art: light is drawn on a coarse grid, brought down to a few colours with an ordered dither, and shown without smoothing."""
import os
os.environ['DARK_Q']='1'
from dark import *
from px import B4,text,place,grow,shift
from logos4 import rim,smooth
def pixels(p,z,cols=30,dith=.05,k=1.55):
    a=1-np.exp(-np.maximum(np.nan_to_num(p.a),0)*k); a=np.clip(a/(1-np.exp(-k)),0,1); h,w=a.shape[:2]; im=Image.fromarray((a*255).astype(np.uint8)); pal=np.array(im.quantize(cols,method=Image.Quantize.MEDIANCUT,kmeans=2).getpalette()[:cols*3],np.float32).reshape(-1,3)/255
    b=(np.tile(B4,(h//4+1,w//4+1))[:h,:w]-.5)[...,None]; q=np.clip(a+b*dith*(.35+a.max(-1,keepdims=True)*1.6),0,1).reshape(-1,1,3); W=np.array([1.,1.25,.9]); i=np.concatenate([(((c-pal[None])*W)**2).sum(-1).argmin(1) for c in np.array_split(q,40)]); return Image.fromarray((pal[i].reshape(h,w,3)*255).astype(np.uint8)).resize((w*z,h*z),0)
def edge(m,a,b): return (m>.5)&~shift(m>.5,a,b)
