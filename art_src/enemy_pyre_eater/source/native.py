"""The owner's picture on its own 128 grid: median of each 16 px block's middle, ground flooded away, the two star marks dropped. Usage: python -I native.py <owner.png> <out pyre_raw.png>"""
import sys
from PIL import Image
import numpy as np
from scipy import ndimage as nd
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
b=a.reshape(128,16,128,16,3).transpose(0,2,1,3,4)[:,:,5:11,5:11].reshape(128,128,36,3)
n=np.median(b,axis=2)
sat=n.max(2)-n.min(2); lum=n.mean(2)
ground=(lum>92)&(sat<26)
lab,k=nd.label(ground); edge=set(lab[0])|set(lab[-1])|set(lab[:,0])|set(lab[:,-1])
bg=np.isin(lab,[e for e in edge if e])
for i in range(1,k+1):
    if (lab==i).sum()>=12: bg|=lab==i
fig=~bg
l,k=nd.label(fig,np.ones((3,3))); s=nd.sum(fig,l,range(1,k+1)); keep=l==(1+int(np.argmax(s)))
print('pieces',sorted(map(int,s))[::-1][:8])
o=np.zeros((128,128,4),np.uint8); o[...,:3]=n; o[...,3]=keep*255
ys,xs=np.where(keep); print('box',xs.min(),ys.min(),xs.max(),ys.max(),'colours',len(np.unique(o[keep][:,:3],axis=0)))
# --- the grey rim the picture's soft edge leaves: outline pixels that are neither dark nor coloured
al=keep.copy(); d=n.astype(int)
for _ in range(2):
    rim=al&~nd.binary_erosion(al,np.ones((3,3)))
    s=d.max(2)-d.min(2); bad=rim&(d.mean(2)>58)&(s<22)
    al&=~bad
l,k=nd.label(al,np.ones((3,3))); s=nd.sum(al,l,range(1,k+1)); al=l==(1+int(np.argmax(s)))
o[...,3]=al*255; o[~al]=0; print('rim off',int(keep.sum()-al.sum()))
Image.fromarray(o).save(sys.argv[2])
