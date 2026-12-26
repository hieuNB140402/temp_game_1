"""wire_blood.py <project> [loose fitting filled]: writes Bloodmail's reworked attacks into enemies.json (only the fx rows)"""
import json,sys
q=sys.argv[1]+'/data/enemies.json'; raw=open(q).read(); D="res://assets/sprites/vfx/enemy_bloodmail/"
def fx(i,at="base",t=0.0,**k): return dict({"id":D+i,"at":at,"t":t,"px":4.96},**k)
def spat(y=0): return [fx("arm_spat","hero_home",dx=55,dy=y,on="PARRY"),{"event":"blood_spat","t":0.0,"on":"PARRY"}]
def loose(h):
    fl=[next(r for r in x['fx'] if 'flare' in r) for x in h]
    h[0]['fx']=[fl[0],{"shake":[3,0.08],"t":-0.14},fx("arm_out",t=-0.14,stays=True),fx("arm_hang",t=-0.14,behind=True,stays=True),fx("arm_wound","hero_home",on="HIT"),{"shake":[8,0.16],"t":0.0},{"event":"blood_cut","t":0.0,"on":"HIT"}]+spat()
    h[1]['fx']=[fl[1],fx("arm_back",t=-0.1,stays=True),fx("arm_wound_2","hero_home",on="HIT"),{"shake":[13,0.24],"t":0.0},{"event":"blood_torn","t":0.0,"on":"HIT"}]+spat()
def fitting(h):
    f=h[0]['fx']; h[0]['fx']=[r for r in f if 'dim' in r or r.get('t',0)<-.9]+[fx("suit_back",t=-0.72,behind=True,stays=True),fx("suit",t=-0.72,stays=True),fx("suit_wound","hero_home",on="HIT"),{"shake":[16,0.28],"t":0.0},{"event":"blood_through","t":0.0,"on":"HIT"}]
def filled(h):
    L=dict(stays=True,until="stagger"); d=next(r for r in h[0]['fx'] if 'dim' in r)
    h[0]['fx']=[d,fx("filled_back",t=-0.83,behind="enemy",**L),fx("filled",t=-0.83,**L),{"shake":[6,0.4],"t":-0.6},fx("arm_wound","hero_home",on="HIT"),{"shake":[10,0.18],"t":0.0},{"event":"blood_great","t":0.0,"on":"HIT"}]+spat()
    h[1]['fx']=[fx("arm_wound_2","hero_home",on="HIT"),{"shake":[11,0.2],"t":0.0},{"event":"blood_great","t":0.0,"on":"HIT"}]+spat()
    d=next(r for r in h[2]['fx'] if 'dim' in r)
    h[2]['fx']=[d,fx("filled_floor","hero_home",0.03,behind=True),fx("chop_wound","hero_home",on="HIT"),{"shake":[22,0.38],"t":0.0},{"event":"blood_chop","t":0.0,"on":"HIT"}]
for n in sys.argv[2:]:
    k=raw.index('"id": "atk_bloodmail_%s"'%n); a=raw.rindex('{',0,k); A,e=json.JSONDecoder().raw_decode(raw[a:]); globals()[n](A['hits']); ind=len(raw[:a])-len(raw[:a].rstrip(' ')); raw=raw[:a]+json.dumps(A,ensure_ascii=False,indent=2).replace('\n','\n'+' '*ind)+raw[a+e:]
json.loads(raw); open(q,'w').write(raw)
