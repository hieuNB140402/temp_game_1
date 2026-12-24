"""Writes both attacks' effects, and the dive's way across, into the game's data: python -I wire.py <project>/data/enemies.json (needs numpy)."""
import json,sys
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'rig'/'tools'; sys.path[:0]=[str(T),str(T/'wip')]
import skyfall_dive as sd
P=Path(sys.argv[1]); d=json.loads(P.read_text()); L=d['enemies']; e=[x for x in (L if isinstance(L,list) else L.values()) if x['id']=='enemy_skullbeak'][0]
V='res://assets/sprites/vfx/enemy_skullbeak/'
def fx(n,t=0.0,at='floor',px=4.96,**k): return dict({'id':V+n,'at':at,'t':t,'px':px},**k)
def home(n,t=0.0,**k): return fx(n,t,'hero_home',dy=-190,**k)
EYE=lambda t:{'flare':'ff5a50','at':'eye','t':t,'size':64}
def ends(n): return [fx(n+'_hit',at='hero_chest',on='HIT'),fx(n+'_parry',at='hero_chest',on='PARRY'),home(n+'_miss',on='DODGE',behind=True)]
fan=[a for a in e['attacks'] if a['id']=='atk_skullbeak_fan'][0]['hits']
fan[0]['fx']=[EYE(-0.46),fx('fan1_wake',-0.30),home('fan1_front',-0.22,until='defence'),{'shake':[5,0.12]}]+ends('fan1')
fan[1]['fx']=[EYE(-0.52),fx('fan2_wake',-0.30),home('fan2_front',-0.20,until='defence'),{'shake':[8,0.18]},fx('lift_gust',-0.25,px=3.31),fx('dust_puff',0.07,px=3.31,stays=True)]+ends('fan2')
dive=[a for a in e['attacks'] if a['id']=='atk_skullbeak_dive'][0]['hits']
def land(n): return [home(n+'_hit',on='HIT'),home(n+'_parry',on='PARRY')]
for k,h in enumerate(dive):
    for q in ('diveFrom','diveMs','early','march','reach'): h.pop(q,None)
    h.update(approach='path',path=sd.path(k))
    if k==0: h['early']=True
dive[0]['fx']=[fx('lift_gust',-0.90,px=3.31),EYE(-0.36),home('dive1_wake',-0.10),{'shake':[5,0.12]}]+land('dive1')
dive[1]['fx']=[EYE(-0.30),home('dive2_wake',-0.10),{'shake':[6,0.14]}]+land('dive2')
dive[2]['fx']=[{'flare':'ff3a3a','at':'eye','t':-0.38,'size':110},home('dive_fall',-0.215,stays=True),
  fx('dive_crack',0.035,'hero_home',dx=34,dy=2,behind=True,stays=True),fx('dive_stones',0.035,'hero_home',dx=34,dy=2,stays=True),{'shake':[12,0.24],'stop':0.06}]+land('dive3')
# the file is laid out by hand: only the two "hits" lists are written anew, one hit a line
text=P.read_text()
for name,hits in (('fan',fan),('dive',dive)):
    a=text.index('"hits": [',text.index('"id": "atk_skullbeak_%s"'%name)); b=text.index('\n          ]',a)
    text=text[:a]+'"hits": [\n'+',\n'.join('            '+json.dumps(h,ensure_ascii=False) for h in hits)+text[b:]
assert json.loads(text)==d; P.write_text(text)
