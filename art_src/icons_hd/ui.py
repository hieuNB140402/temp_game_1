import sys; sys.path.insert(0,'.')
from cut import *
names="coin gem key gear gift scroll ad bag chest shop helmet torii swords star skull sword drop fog heart shield lock armor ring talisman chest_gold bolt close check stone music sound hourglass".split()
M=int(sys.argv[1]) if len(sys.argv)>1 else 13
out={}
SPEC={'close':{'m':17},'chest_gold':{'m':16,'kw':{'tol':int(sys.argv[2]) if len(sys.argv)>2 else 60}}}
for i,n in enumerate(names):
    col,row=i%8,i//8
    L=111+round(195.6*col); T=303+223*row
    m=SPEC.get(n,{}).get('m',M)
    img,bg=cut((L+m,T+m,L+156-m,T+156-m),**SPEC.get(n,{}).get('kw',{}))
    out[n]=img; print(n,img.size,bg.astype(int))
sheet=Image.new('RGBA',(8*140,4*140),(70,40,40,255))
for i,n in enumerate(names):
    sheet.alpha_composite(fit(out[n],128),((i%8)*140+6,(i//8)*140+6))
sheet.save('ui_preview.png')
import pickle; pickle.dump({k:(v.tobytes(),v.size) for k,v in out.items()},open('ui.pkl','wb'))
