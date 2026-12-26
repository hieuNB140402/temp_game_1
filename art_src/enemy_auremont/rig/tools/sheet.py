"""Contact sheet of a clip, drawn without the engine: python sheet.py <rig dir> <clip> <out.png> <t,t,...>"""
import json,sys,math
sys.path.insert(0,sys.path[0]+'/art/rig/tools')
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import king_pose as vp
def draw(d,rig,pose,hide=(),G=4,w=170,h=150,ox=22,oy=0):
    r=vp.Rig({p['name']:p for p in rig['parts']}); im=np.zeros((h,w,4),np.uint8)
    yy,xx=np.mgrid[0:h,0:w]+0.5; X=(xx-ox-65+0)*G+500+0; Y=(yy-oy-123.5-10)*G+860
    fr=rig['flicker']
    for p in sorted(rig['parts'],key=lambda p:p['z']):
        if p['name'] in hide: continue
        t=np.asarray(Image.open(d/p['texture']).convert('RGBA'))
        if p['name'] in fr['parts']: t=t[:,:t.shape[1]//fr['frames']]
        a,b,c,e,x,y=r.matrix(pose,p['name']); det=a*e-b*c
        if abs(det)<1e-9: continue
        u=(e*(X-x)-b*(Y-y))/det+p['pivot'][0]-p['origin'][0]; v=(-c*(X-x)+a*(Y-y))/det+p['pivot'][1]-p['origin'][1]
        ui,vi=np.floor(u).astype(int),np.floor(v).astype(int); ok=(ui>=0)&(vi>=0)&(ui<t.shape[1])&(vi<t.shape[0]); q=np.zeros_like(im); q[ok]=t[vi[ok],ui[ok]]; m=q[...,3]>0; im[m]=q[m]
    return im
if __name__=='__main__':
    d=Path(sys.argv[1]); rig=json.loads((d/'rig.json').read_text()); an=rig['anims'][sys.argv[2]]; ts=[float(x) for x in sys.argv[4].split(',')]; k=3
    o=Image.new('RGB',(170*k*len(ts[:5]),150*k*((len(ts)+4)//5)),(104,108,122)); D=ImageDraw.Draw(o)
    def hid(t):
        h=set()
        for sl,al in rig.get('swaps',{}).items():
            sh=sl
            for k in an.get('swap',{}).get(sl,[]):
                if t+1e-4>=k[0]: sh=k[1]
            h|=set(al)-{sh}
        return h
    for i,t in enumerate(ts):
        a=draw(d,rig,vp.sample(an,t),hid(t)).astype(int); a[...,:3]=np.minimum(255,a[...,:3]*1.35+10); im=Image.fromarray(a.astype(np.uint8)).resize((170*k,150*k),0); o.paste(im,((i%5)*170*k,(i//5)*150*k),im); D.text(((i%5)*170*k+6,(i//5)*150*k+4),f'{t:.2f}',fill='yellow')
    o.save(sys.argv[3])
