"""Four effect icons composed of the owner's own pictures (source64): pierce, cleanse, extra (one more action), crit (Task 20.239). System python3 with Pillow.
Usage: python3 make_effects.py <project>/assets/sprites/ui/status      (a new file there needs mipmaps on in its .import)"""
import os
import sys
from PIL import Image,ImageEnhance,ImageDraw
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'source64','').replace('\\','/'); o=sys.argv[1]
def L(n): return Image.open(R+n+'.png').convert('RGBA')
def shade(i,k,sat=1.0):
    a=i.getchannel('A'); r=ImageEnhance.Color(ImageEnhance.Brightness(i.convert('RGB')).enhance(k)).enhance(sat).convert('RGBA'); r.putalpha(a); return r
def fit(i,s): i=i.crop(i.getbbox()); k=s/max(i.size); return i.resize((round(i.width*k),round(i.height*k)),Image.BOX if k<1 else 0)
def hard(i):
    a=i.getchannel('A').point(lambda v:255 if v>110 else 0); i.putalpha(a); return i
def rim(i,c=(18,12,16,255),n=1):
    b=Image.new('RGBA',(64,64)); m=i.getchannel('A').point(lambda v:255 if v>60 else 0)
    for dx in range(-n,n+1):
        for dy in range(-n,n+1): b.paste(c,(dx,dy),m)
    b.alpha_composite(i); return b
def put(b,i,xy): l=Image.new('RGBA',(64,64)); l.alpha_composite(i,xy); b.alpha_composite(rim(l)); return b
def plus(c1=(150,255,140),c2=(52,170,70)):
    i=Image.new('RGBA',(22,22)); d=ImageDraw.Draw(i); d.rectangle((7,0,14,21),fill=c2); d.rectangle((0,7,21,14),fill=c2); d.rectangle((8,1,12,19),fill=c1); d.rectangle((1,8,19,12),fill=c1); return i
def spark(n,c):
    i=Image.new('RGBA',(2*n+1,2*n+1)); d=ImageDraw.Draw(i)
    for t in range(n+1):
        w=max(0,(n-t)*(n-t)//(n*2)) if t else n//2
        col=(255,255,255,255) if t<n//2 else c
        d.line((n-t,n-w//2,n-t,n+w//2),fill=col); d.line((n+t,n-w//2,n+t,n+w//2),fill=col); d.line((n-w//2,n-t,n+w//2,n-t),fill=col); d.line((n-w//2,n+t,n+w//2,n+t),fill=col)
    return i
# pierce: a plain shield run through by the owner's sword
b=Image.new('RGBA',(64,64)); sh=hard(fit(shade(L('34_shield'),1.0,.1),52)); b.alpha_composite(sh,((64-sh.width)//2,6))
sw=hard(fit(L('12_sword'),62)); put(b,sw,((64-sw.width)//2,1)); b.save(o+'/pierce.png')
# cleanse: the chain of a curse lets go in a white light
b=hard(shade(L('64_bind'),2.0,.8)); d=Image.new('L',(64,64),0); ImageDraw.Draw(d).ellipse((17,17,47,47),fill=255); b.paste((0,0,0,0),(0,0),d)
put(b,spark(19,(150,240,255,255)),(13,13)); b.save(o+'/cleanse.png')
# extra: two swords and a plus
b=L('09_swords'); put(b,plus(),(41,41)); b.save(o+'/extra.png')
L('10_star').save(o+'/crit.png')
