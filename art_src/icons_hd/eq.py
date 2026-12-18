import sys, pickle; sys.path.insert(0,'.')
from cut import *
ids=[["eq_iron_katana","eq_grave_cleaver","eq_oathbreaker_blade","eq_crimson_reaper"],
["eq_tattered_haori","eq_penitent_shroud","eq_crypt_plate","eq_sovereign_mail"],
["eq_bone_signet","eq_iron_band","eq_blood_loop","eq_eclipse_band"],
["eq_ember_charm","eq_ashen_rosary","eq_void_bell","eq_warden_seal"]]
X=[353,547,741,934]; Y=[1534,1717,1899,2081]
M=int(sys.argv[1]); T=int(sys.argv[2])
out={}
for r,row in enumerate(ids):
    for c,n in enumerate(row):
        img,bg=cut((X[c]+M,Y[r]+M,X[c]+124-M,Y[r]+121-M),tol={"eq_crimson_reaper":56}.get(n,T),drop_touch=0.3,holes=30)
        out[n]=img; print(n,img.size,bg.astype(int))
sheet=Image.new('RGBA',(4*140,4*140),(70,40,40,255))
for r,row in enumerate(ids):
    for c,n in enumerate(row): sheet.alpha_composite(fit(out[n],128),(c*140+6,r*140+6))
sheet.save('eq_preview.png'); pickle.dump({k:(v.tobytes(),v.size) for k,v in out.items()},open('eq.pkl','wb'))
