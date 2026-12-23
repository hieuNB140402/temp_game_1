"""Draw a clip without the game: python -I preview.py <rig dir> <clip> <out gif> [fps] ; also <out>_khung.png with 6 frames."""
import json,math,sys
from pathlib import Path
import numpy as np
from PIL import Image
R=Path(sys.argv[1]); r=json.loads((R/'rig.json').read_text()); fps=float(sys.argv[4]) if len(sys.argv)>4 else 25
P={p['name']:p for p in r['parts']}; T={n:Image.open(R/p['texture']).convert('RGBA') for n,p in P.items()}; K=r['scale']
def samp(keys,t):
    if t<=keys[0][0]: return keys[0][1:6]
    for a,b in zip(keys,keys[1:]):
        if t<=b[0]: u=(t-a[0])/max(1e-9,b[0]-a[0]); return [a[i]+(b[i]-a[i])*u for i in range(1,6)]
    return keys[-1][1:6]
def draw(an,t):
    tr={q['part']:samp(q['keys'],t) for q in an['tracks']}; M={}
    def mat(n):
        if n in M: return M[n]
        p=P[n]; dx,dy,ro,sx,sy=tr.get(n,(0,0,0,1,1)); c,s=math.cos(math.radians(ro)),math.sin(math.radians(ro))
        pp=P[p['parent']]['pivot'] if p['parent'] else (0,0)
        L=np.array([[c*sx,-s*sy,p['pivot'][0]-pp[0]+dx],[s*sx,c*sy,p['pivot'][1]-pp[1]+dy],[0,0,1]]); M[n]=(mat(p['parent']) if p['parent'] else np.eye(3))@L; return M[n]
    S=int(r['size']*K); c=Image.new('RGBA',(S,S),(62,66,82,255))
    hide=set()
    for slot,al in r.get('swaps',{}).items():
        sh=slot
        for a,b in an.get('swap',{}).get(slot,[]):
            if t+1e-4>=a: sh=b
        hide|=set(al)-{sh}
    for p in sorted(P.values(),key=lambda p:p['z']):
        if p['name'] in hide: continue
        n=p['name']; A=np.diag([K,K,1])@mat(n)@np.array([[1,0,p['origin'][0]-p['pivot'][0]],[0,1,p['origin'][1]-p['pivot'][1]],[0,0,1]]); I=np.linalg.inv(A)
        c.alpha_composite(T[n].transform((S,S),Image.AFFINE,tuple(I[:2].ravel()),Image.BICUBIC))
    return c.convert('RGB')
if __name__=='__main__':
    an=r['anims'][sys.argv[2]]; n=int(round(an['duration']*fps)); f=[draw(an,i/fps) for i in range(n+(0 if an['loop'] else 1))]
    f[0].save(sys.argv[3],save_all=True,append_images=f[1:],duration=int(1000/fps),loop=0)
    w,h=f[0].size; g=Image.new('RGB',(w*3,h*2)); [g.paste(f[int(i*(len(f)-1)/5)],(i%3*w,i//3*h)) for i in range(6)]; g.save(sys.argv[3][:-4]+'_khung.png')
