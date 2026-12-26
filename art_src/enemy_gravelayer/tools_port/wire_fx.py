"""wire_fx.py <project> [rest tamp stone]: writes the Gravelayer's reworked attacks into enemies.json (only the fx rows)"""
import json,sys
q=sys.argv[1]+'/data/enemies.json'; raw=open(q).read(); D="res://assets/sprites/vfx/enemy_gravelayer/"
def fx(i,at="base",t=0.0,**k): return dict({"id":D+i,"at":at,"t":t,"px":4.96},**k)
def rest(h):
    fl=next(r for r in h[0]['fx'] if 'flare' in r)
    h[0]['fx']=[fx("lay_push",t=-1.36),fx("lay_land",t=-0.96),{"shake":[12,0.2],"t":-0.96},fl,fx("lay_fall",t=-0.16),fx("lay_back","hero_home",0.045,behind=True,stays=True),fx("lay_front","hero_home",0.045,stays=True),{"shake":[17,0.28],"t":0.045,"stays":True},fx("lay_hit","hero_chest",on="HIT"),{"event":"grave_laid","t":0.0,"on":"HIT"},{"shake":[7,0.14],"t":0.645,"stays":True}]
def tamp(h):
    a,b=(next(r for r in x['fx'] if 'flare' in r) for x in h); G=dict(stays=True)
    h[0]['fx']=[fx("lay_push",t=-1.2),fx("lay_land",t=-0.86),{"shake":[8,0.15],"t":-0.86},a,fx("ram_fall_1",t=-0.14),fx("ram_1_back","hero_home",0.03,behind=True,**G),fx("ram_1_front","hero_home",0.03,**G),{"shake":[10,0.18],"t":0.03,"stays":True},fx("ram_hit","hero_chest",on="HIT"),{"event":"grave_tamped","t":0.0,"on":"HIT"}]
    h[1]['fx']=[b,fx("ram_fall_2",t=-0.14),fx("ram_2_back","hero_home",0.03,behind=True,**G),fx("ram_2_front","hero_home",0.03,**G),{"shake":[19,0.3],"t":0.03,"stays":True},fx("ram_hit","hero_chest",on="HIT"),{"event":"grave_laid","t":0.0,"on":"HIT"},{"shake":[6,0.12],"t":0.40,"stays":True}]
NEW={"stone_hole_back":"tomb_hole_back","stone_held":"tomb_held","stone_hole_front":"tomb_hole_front","stone_fly":"tomb_fly","stone_bite":"tomb_bite","stone_burst":"tomb_burst","stone_cut":"tomb_cut","stone_past":"tomb_past"}
def stone(h):
    for r in h[0]['fx']:
        k=r.get('id','').split('/')[-1]
        if k in NEW: r['id']=D+NEW[k]
    f=h[0]['fx']; i=next(i for i,r in enumerate(f) if r.get('shake') and r.get('on')=='HIT'); f[i]={"shake":[17,0.28],"t":0.05,"on":"HIT"}
    if not any(r.get('shake')==[7,0.14] for r in f): f.insert(i+1,{"shake":[7,0.14],"t":0.4,"on":"HIT"})
for n in sys.argv[2:]:
    k=raw.index('"id": "atk_gravelayer_%s"'%n); a=raw.rindex('{',0,k); A,e=json.JSONDecoder().raw_decode(raw[a:]); globals()[n](A['hits']); ind=len(raw[:a])-len(raw[:a].rstrip(' ')); raw=raw[:a]+json.dumps(A,ensure_ascii=False,indent=2).replace('\n','\n'+' '*ind)+raw[a+e:]
json.loads(raw); open(q,'w').write(raw)
