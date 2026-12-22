"""Cuts the 36 skill pictures from the captures of tools/rig/skill_art_shot.gd: python3 crop_pictures.py <out dir> <raw captures dir>; the crops are in pictures_spec.txt."""
# frame, big centre x,y and side; tile centre x,y and width (raw px of the 1080x900 band)
import os,sys
from PIL import Image
R=os.path.join(sys.argv[2],''); OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
SPEC=eval(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pictures_spec.txt')).read())
def cut(im,cx,cy,w,h,tw,th):
    x=min(max(0,cx-w/2),1080-w); y=min(max(0,cy-h/2),900-h)
    c=im.crop((round(x),round(y),round(x+w),round(y+h)))
    return c.resize((tw,th),Image.NEAREST if w<=tw else Image.BOX)
for sid,(f,b,t) in SPEC.items():
    im=Image.open(f'{R}sk_{sid}/f_{f:03d}.png').convert('RGB')
    cut(im,b[0],b[1],b[2],b[2],372,372).quantize(96,dither=0).save(f'{OUT}/sk_{sid}.png',optimize=True)
    cut(im,t[0],t[1],t[2],t[2]*0.62,232,144).quantize(64,dither=0).save(f'{OUT}/sk_{sid}_s.png',optimize=True)
