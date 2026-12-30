"""Small tools for the store pictures: shapes on a cell grid, ramps with an ordered dither, gothic letters."""
import os,numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
SS=8
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.+1/32
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def grid(w,h): y,x=np.mgrid[0:h,0:w]; return x+.5,y+.5
def poly(w,h,*ps,t=.5):
    im=Image.new('L',(w*SS,h*SS)); d=ImageDraw.Draw(im)
    for p in ps: d.polygon([(a*SS,b*SS) for a,b in p],fill=255)
    return np.array(im.resize((w,h),Image.BOX))/255.>=t
def ramp(v,cols,dither=1.):
    """v 0..1 -> colours of the ramp, dithered between neighbours"""
    h,w=v.shape; b=np.tile(B4,(h//4+1,w//4+1))[:h,:w]; n=len(cols)-1
    i=np.clip(np.floor(np.clip(v,0,1)*n+(b-.5)*dither+.5),0,n).astype(int)
    return np.array([rgb(c) for c in cols],np.uint8)[i]
def put(img,mask,col): img[mask]=rgb(col) if isinstance(col,str) else (col[mask] if isinstance(col,np.ndarray) else col)
def font(px,wght=900,gothic=True):
    f=ImageFont.truetype(ROOT+'/assets/fonts/'+('GrenzeGotisch[wght].ttf' if gothic else 'Grenze-Bold.ttf'),px)
    if gothic: f.set_variation_by_axes([wght])
    return f
def text(s,px,wght=900,gothic=True,track=0,t=.45):
    """mask of a line of letters, cut close"""
    f=font(px*SS,wght,gothic); im=Image.new('L',(int(f.getlength(s))+(len(s)*abs(track)+8)*SS,px*2*SS)); d=ImageDraw.Draw(im); x=2*SS
    for c in s: d.text((x,px*SS//3),c,font=f,fill=255); x+=f.getlength(c)+track*SS
    a=np.array(im.resize((im.width//SS,im.height//SS),Image.BOX))/255.>=t
    ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]; return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def place(w,h,m,x,y):
    o=np.zeros((h,w),bool); mh,mw=m.shape; x0,y0=max(x,0),max(y,0); x1,y1=min(x+mw,w),min(y+mh,h)
    if x1>x0 and y1>y0: o[y0:y1,x0:x1]=m[y0-y:y1-y,x0-x:x1-x]
    return o
def grow(m,n=1,diag=False):
    for _ in range(n):
        q=np.pad(m,1); k=q[1:-1,1:-1]|q[:-2,1:-1]|q[2:,1:-1]|q[1:-1,:-2]|q[1:-1,2:]
        if diag: k|=q[:-2,:-2]|q[2:,2:]|q[:-2,2:]|q[2:,:-2]
        m=k
    return m
def shift(m,dx,dy): return place(m.shape[1],m.shape[0],m,dx,dy)
def save(img,z,path):
    im=Image.fromarray(img); im=im.resize((im.width*z,im.height*z),0); im.save(path,optimize=True); print(path,im.size)
