"""Crops the 13 + 1 skill pictures of Valeria from the frames of tools/rig/skill_art_shot.gd: <id>.png (372) and <id>_s.png (232 x 144, the battle button). usage: skill_tiles.py <frames> <out>"""
import sys
from PIL import Image
C={"nib":(9,88,88,150),"riposte":(9,150,91,110),"wave":(14,72,85,125),"tendon":(18,152,92,112),"fang":(18,152,88,115),"breaker":(16,155,85,115),"barrage":(22,155,92,106),"lance":(19,95,88,160),"harvest":(17,153,86,115),
"guillotine":(21,143,72,132),"storm":(22,140,78,114),"judgment":(41,112,92,172),"awaken":(50,80,78,112),"basic":(12,135,88,100)}
for k,(f,cx,cy,s) in C.items():
    a=Image.open('%s/sk_valeria_%s/f_%03d.png'%(sys.argv[1],k,f)).convert('RGB'); cx*=5; cy*=5; s*=5
    x=min(max(0,cx-s//2),1080-s); y=min(max(0,cy-s//2),900-s); a.crop((x,y,x+s,y+s)).resize((372,372),Image.LANCZOS).save('%s/sk_valeria_%s.png'%(sys.argv[2],k))
    w=min(1080,int(s*1.12)); h=int(w*144/232); x=min(max(0,cx-w//2),1080-w); y=max(0,cy-h//2); a.crop((x,y,x+w,y+h)).resize((232,144),Image.LANCZOS).save('%s/sk_valeria_%s_s.png'%(sys.argv[2],k))
