"""wire_fx.py <project> [loose blood finish]: writes the Half-Given's reworked attacks into enemies.json (only the fx rows)"""
import json,sys
q=sys.argv[1]+'/data/enemies.json'; raw=open(q).read(); D="res://assets/sprites/vfx/enemy_half_given/"
def fx(i,t=0.0,**k): return dict({"id":D+i,"at":"hero_home","t":t,"px":4.96},**k)
def pair(i,t): return [fx(i+"_back",t,behind=True,stays=True),fx(i+"_front",t,stays=True)]
def lands(e): return {"event":e,"t":0.0,"on":"HIT"}
def loose(h):
    h[0]['fx']=[r for r in h[0]['fx'] if r['t']<-0.5]+pair("rend_hew",-0.135)+[{"shake":[22,0.36],"t":0.0},{"stop":0.05,"shake":[8,0.2],"t":0.07,"on":"HIT","stays":True},fx("rend_down",on="HIT"),lands("flesh_cloven")]
    h[1]['fx']=pair("rend_out",-0.14)+[{"shake":[15,0.26],"t":0.0},{"stop":0.05,"shake":[6,0.2],"t":0.07,"on":"HIT","stays":True},fx("rend_up",on="HIT"),lands("flesh_ripped")]
def blood(h):
    h[0]['fx']=[{"shake":[3,0.14],"t":-0.7},fx("clot_fling",-0.74),fx("clot_pool",-0.54,behind=True,stays=True)]+pair("clot_one",-0.09)+[{"shake":[12,0.24],"t":0.0},{"stop":0.04,"shake":[5,0.16],"t":0.07,"on":"HIT","stays":True},fx("clot_pierced",on="HIT"),lands("blood_pierced")]
    h[1]['fx']=pair("clot_two",-0.09)+[{"shake":[12,0.24],"t":0.0},{"stop":0.04,"shake":[5,0.16],"t":0.07,"on":"HIT","stays":True},fx("clot_pierced",on="HIT",flip=True),lands("blood_pierced")]
    h[2]['fx']=[next(r for r in h[2]['fx'] if 'dim' in r)]+pair("clot_all",-0.09)+[{"shake":[22,0.4],"t":0.0},{"stop":0.06,"shake":[8,0.2],"t":0.07,"on":"HIT","stays":True},fx("clot_impaled",on="HIT"),lands("blood_impaled")]
def finish(h):
    h[0]['fx']=pair("unshut_1",-0.46)+[{"shake":[14,0.24],"t":0.0},{"stop":0.05,"shake":[6,0.16],"t":0.07,"on":"HIT","stays":True},fx("unshut_through",on="HIT"),lands("knife_through")]
    h[1]['fx']=[fx("unshut_2",-0.42,stays=True),{"shake":[14,0.24],"t":0.0},{"stop":0.05,"shake":[6,0.16],"t":0.07,"on":"HIT","stays":True},fx("unshut_fallen",on="HIT"),lands("knife_fallen")]
    h[2]['fx']=[next(r for r in h[2]['fx'] if 'dim' in r),fx("unshut_3",-0.5,stays=True),{"shake":[24,0.42],"t":0.0},{"stop":0.06,"shake":[8,0.2],"t":0.07,"on":"HIT","stays":True},fx("unshut_severed",on="HIT"),lands("knife_severed")]
for n in sys.argv[2:]:
    k=raw.index('"id": "atk_half_%s"'%n); a=raw.rindex('{',0,k); A,e=json.JSONDecoder().raw_decode(raw[a:]); globals()[n](A['hits']); ind=len(raw[:a])-len(raw[:a].rstrip(' ')); raw=raw[:a]+json.dumps(A,ensure_ascii=False,indent=2).replace('\n','\n'+' '*ind)+raw[a+e:]
json.loads(raw); open(q,'w').write(raw)
