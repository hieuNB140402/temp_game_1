import sys, pickle; sys.path.insert(0,'.')
from cut import *
P=os.path.join(HERE,'../../../assets/sprites/')
ui=pickle.load(open('ui.pkl','rb')); eq=pickle.load(open('eq.pkl','rb'))
L=lambda d,k: Image.frombytes('RGBA',d[k][1],d[k][0])
names="coin gem key gear gift scroll ad bag chest shop helmet torii swords star skull sword drop fog heart shield lock armor ring talisman chest_gold bolt close check stone music sound hourglass".split()
S,ST,O,C=96,100,2,6
rows=(len(names)+C-1)//C
atlas=Image.new('RGBA',(O+C*ST-(ST-S)+O-2+2, O+rows*ST))  # 602 x 602
atlas=Image.new('RGBA',(C*ST+O,rows*ST+O))
for i,n in enumerate(names):
    atlas.alpha_composite(fit(L(ui,n),S,0.03),(O+(i%C)*ST,O+(i//C)*ST))
atlas.save(P+'ui/home_icons.png'); print('atlas',atlas.size)
for k in eq: fit(L(eq,k),128,0.05).save(P+'items/%s.png'%k)
# hell ember
def cutbox(b,**kw): return cut(b,**kw)[0]
static=cutbox((105,1290,205,1395)); fit(static,64,0.04).save(P+'items/icon_hell_ember.png')
fr=[cutbox(b) for b in [(1095,1262,1185,1380),(1240,1262,1335,1380),(1380,1262,1490,1380),(1525,1262,1640,1380)]]
hmax=max(f.size[1] for f in fr); wmax=max(f.size[0] for f in fr); sc=60/max(hmax,wmax)
sheet=Image.new('RGBA',(2+4*68,68))
for i,f in enumerate(fr):
    r=f.resize((round(f.size[0]*sc),round(f.size[1]*sc)),Image.LANCZOS)
    sheet.alpha_composite(r,(2+i*68+(64-r.size[0])//2, 2+62-r.size[1]))
sheet.save(P+'items/icon_hell_ember_idle.png'); print('ember',[f.size for f in fr])
# code-drawn replacements
fit(cutbox((1195,1540,1285,1645)),64,0.04).save(P+'ui/icon_pause.png')
fit(cutbox((1348,1548,1438,1640)),64,0.0).save(P+'ui/icon_dot.png')
fit(cutbox((1580,1545,1648,1640)),64,0.04).save(P+'ui/icon_chevron.png')  # points right
app=Image.open(SRC).convert('RGBA').crop((1249,1849,1578,2178))
app.resize((512,512),Image.LANCZOS).save(P+'app_icon.png'); app.resize((192,192),Image.LANCZOS).save(P+'app_icon_192.png')
# review sheet
rv=Image.new('RGBA',(atlas.size[0]+20+4*132, max(atlas.size[1], 4*132)+200),(52,46,44,255))
rv.alpha_composite(atlas,(0,0))
for i,k in enumerate(sorted(eq, key=list(eq).index)):
    rv.alpha_composite(Image.open(P+'items/%s.png'%k),(atlas.size[0]+20+(i%4)*132,(i//4)*132))
y=max(atlas.size[1],528)+10; x=0
for f in ['items/icon_hell_ember.png','items/icon_hell_ember_idle.png','ui/icon_pause.png','ui/icon_dot.png','ui/icon_chevron.png']:
    im=Image.open(P+f); rv.alpha_composite(im,(x,y)); x+=im.size[0]+20
rv.alpha_composite(Image.open(P+'app_icon_192.png').resize((180,180)),(x,y))
rv.save('review.png')
