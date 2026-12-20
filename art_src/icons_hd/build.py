import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cut import *
P=sys.argv[1].rstrip('/')+'/assets/sprites/'
# UI atlas: 6 columns, 96 px cells, step 100, origin 2
S,ST,O,C=96,100,2,6; rows=(len(UI)+C-1)//C
atlas=Image.new('RGBA',(C*ST+O,rows*ST+O)); ub=ui_boxes()
for i,n in enumerate(UI):
    im=cut(ub[n],min_area=12,holes=40 if n=='ring' else 0)
    atlas.alpha_composite(fit_px(im,S,0.03),(O+(i%C)*ST,O+(i//C)*ST))
atlas.save(P+'ui/home_icons.png')
eb=eq_boxes()
RINGS={'eq_bone_signet','eq_iron_band','eq_blood_loop','eq_eclipse_band','eq_ashen_rosary'}
for n,bx in eb.items(): fit_px(cut(bx,min_area=12,holes=40 if n in RINGS else 0),128,0.05).save(P+'items/%s.png'%n)
# Hell Ember: static + 4-frame flicker built from the burning version
fit_px(cut(MISC['ember']),64,0.04).save(P+'items/icon_hell_ember.png')
idle=cut(MISC['ember_idle'])
a=np.asarray(idle).astype(float); rgb=a[...,:3]
flame=(rgb[...,0]>150)&(rgb[...,0]>rgb[...,2]*1.6)&(a[...,3]>0)   # warm, bright pixels = fire and glowing cracks
def frame(gain,dy):
    b=a.copy(); b[...,:3][flame]=np.clip(rgb[flame]*gain,0,255)
    img=Image.fromarray(b.astype(np.uint8),'RGBA')
    if dy:
        top=Image.fromarray(np.where(flame[...,None],b,0).astype(np.uint8),'RGBA')
        img.alpha_composite(top,(0,-dy))
    return img
frames=[frame(1.0,0),frame(1.15,1),frame(1.25,2),frame(1.1,1)]
sheet=Image.new('RGBA',(2+4*68,68))
for i,f in enumerate(frames): sheet.alpha_composite(fit_px(f,64,0.03),(2+i*68,2))
sheet.save(P+'items/icon_hell_ember_idle.png')
fit_px(cut(MISC['pause']),64,0.06).save(P+'ui/icon_pause.png')
fit_px(cut(MISC['dot']),64,0.02).save(P+'ui/icon_dot.png')
fit_px(cut(MISC['chev_r']),64,0.06).save(P+'ui/icon_chevron.png')
app=cut(MISC['app'],tol=6)
app=app.crop((0,4,app.size[0],app.size[1]))
w,h=app.size; side=min(w,h); app=app.crop(((w-side)//2,(h-side)//2,(w-side)//2+side,(h-side)//2+side))
for sz,name in [(512,'app_icon.png'),(192,'app_icon_192.png')]:
    k=int(np.ceil(sz/side)); app.resize((side*k,side*k),Image.NEAREST).resize((sz,sz),Image.LANCZOS).convert('RGBA').save(P+name)
print('ok', atlas.size, app.size)
