"""wire_fx.py <project> [sip rope well]: writes the Welltaster's reworked attacks into enemies.json (only the fx rows)"""
import json,sys
q=sys.argv[1]+'/data/enemies.json'; raw=open(q).read(); D="res://assets/sprites/vfx/enemy_welltaster/"
def fx(i,at="base",t=0.0,px=4.96,**k): return dict({"id":D+i,"at":at,"t":t,"px":px},**k)
def sip(h):
    fl=next(r for r in h[0]['fx'] if 'flare' in r)
    h[0]['fx']=[fl,fx("gust",t=-0.47,px=3.31),fx("gust",t=0.0,px=3.31,stays=True),fx("gulp_skim","hero_home",-0.42),fx("gulp_rise","hero_home",-0.1,stays=True),fx("gulp_hit","hero_home",on="HIT"),{"event":"well_scooped","t":0.0,"on":"HIT"},{"shake":[9,0.16],"t":0.0,"on":"HIT"}]
    h[1]['fx']=[fx("gulp_draw","palm",-0.36),fx("gulp_back","hero_home",-0.02,behind=True,stays=True),fx("gulp_front","hero_home",-0.02,stays=True),{"event":"well_drunk","t":0.0,"on":"HIT"},{"shake":[15,0.26],"t":0.0,"stays":True}]
def rope(h):
    a=h[0]['fx']; h[0]['fx']=[r for r in a if 'rope_1' in r.get('id','') or 'flare' in r or r.get('t')==-0.5]+[fx("lash_trip","hero_home",on="HIT"),{"event":"rope_hooked","t":0.0,"on":"HIT"},{"shake":[10,0.18],"t":0.0,"on":"HIT"}]
    h[1]['fx']=[next(r for r in h[1]['fx'] if 'rope_2' in r.get('id','')),fx("lash_back","hero_home",0.02,behind=True,stays=True),fx("lash_front","hero_home",0.02,stays=True),fx("lash_hit","hero_home",on="HIT"),{"event":"rope_lashed","t":0.0,"on":"HIT"},{"shake":[20,0.32],"t":0.02,"stays":True}]
def well(h):
    for i in (0,1):
        W=lambda **k: fx("squall_%d"%(i+1),**k)
        h[i]['fx']=([fx("gust",t=-1.0,px=3.31)] if i==0 else [])+[W(at="chest",t=-0.27,to="hero_chest",travel=0.27,aim=True,life=0.27,until="defence"),fx("squall_hit","hero_home",on="HIT"),{"event":"wind_struck","t":0.0,"on":"HIT"},{"shake":[9 if i==0 else 11,0.17],"t":0.0,"on":"HIT"},W(at="hero_home",t=0.0,dy=-190,to="hero_home",to_dx=-330,to_dy=-150,travel=0.18,life=0.18,on="DODGE",behind=True),fx("squall_hit","hero_home",on="PARRY",behind=True)]
    h[2]['fx']=[fx("deep_pour","palm",-0.84,stays=True),fx("deep_back","hero_home",-0.92,behind=True,stays=True),fx("deep_front","hero_home",-0.92,stays=True),fx("deep_over","hero_home",on="HIT"),{"event":"well_up","t":0.0,"on":"HIT"},{"shake":[6,0.4],"t":-0.8},{"shake":[5,0.35],"t":-0.35},{"shake":[22,0.38],"t":0.0,"stays":True}]
for n in sys.argv[2:]:
    k=raw.index('"id": "atk_welltaster_%s"'%n); a=raw.rindex('{',0,k); A,e=json.JSONDecoder().raw_decode(raw[a:]); globals()[n](A['hits']); ind=len(raw[:a])-len(raw[:a].rstrip(' ')); raw=raw[:a]+json.dumps(A,ensure_ascii=False,indent=2).replace('\n','\n'+' '*ind)+raw[a+e:]
json.loads(raw); open(q,'w').write(raw)
