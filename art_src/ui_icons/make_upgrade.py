"""The picture on every UPGRADE button of the gear (PLAN Task 20.106): a hammer coming down on the anvil, 32 x 32 pixels in flat tones with a dark rim.
  <python with Pillow> -I make_upgrade.py <project>/assets/sprites/ui/icon_upgrade.png   (drawn at twice its size)"""
import sys
from PIL import Image, ImageDraw
INK=(20,16,20,255); S1,S2,S3,S4=(236,232,220,255),(176,180,186,255),(112,118,130,255),(66,70,84,255)
W1,W2,W3=(168,112,66,255),(116,72,44,255),(72,44,32,255); F1,F2=(255,236,150,255),(255,140,40,255)
def rim(im):
    o=im.copy(); p=im.load(); q=o.load()
    for y in range(32):
        for x in range(32):
            if p[x,y][3]==0 and any(0<=x+a<32 and 0<=y+b<32 and p[x+a,y+b][3] for a,b in ((1,0),(-1,0),(0,1),(0,-1))): q[x,y]=INK
    return o
def new(): im=Image.new('RGBA',(32,32)); return im,ImageDraw.Draw(im)
def hammer():
    im,d=new()   # the anvil
    d.polygon([(2,18),(8,18),(8,22),(5,21)],fill=S3); d.rectangle((8,18,28,22),fill=S3); d.rectangle((2,18,28,18),fill=S1); d.rectangle((8,19,28,19),fill=S2)
    d.rectangle((12,23,22,25),fill=S4); d.rectangle((8,26,26,29),fill=S3); d.rectangle((8,26,26,26),fill=S2); d.rectangle((20,27,26,29),fill=S4)
    im=rim(im); h,d=new()   # the hammer, coming down
    d.line((18,9,29,3),fill=W2,width=3); d.line((18,8,29,2),fill=W1)
    d.polygon([(9,5),(16,2),(20,12),(13,15)],fill=S2); d.polygon([(9,5),(12,4),(16,14),(13,15)],fill=S1); d.polygon([(17,5),(18,5),(20,12),(18,13)],fill=S3)
    im.alpha_composite(rim(h)); d=ImageDraw.Draw(im)
    for x,y,c in ((7,15,F1),(5,13,F2),(3,10,F2),(9,16,F1),(22,15,F1),(24,13,F2),(6,9,F1)): d.rectangle((x,y,x+1,y+1),fill=c)
    return im
hammer().resize((64,64),0).save(sys.argv[1])
