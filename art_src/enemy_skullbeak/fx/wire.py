"""Writes both attacks' effects, and the bird's way across in both, into the game's data: python -I wire.py <project>/data/enemies.json (needs numpy)."""
import json,sys
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'rig'/'tools'; sys.path[:0]=[str(T),str(T/'wip')]
import feather_fan as ff, skyfall_dive as sd
P=Path(sys.argv[1]); d=json.loads(P.read_text()); L=d['enemies']; e=[x for x in (L if isinstance(L,list) else L.values()) if x['id']=='enemy_skullbeak'][0]
V='res://assets/sprites/vfx/enemy_skullbeak/'
def fx(n,t=0.0,at='floor',px=4.96,**k): return dict({'id':V+n,'at':at,'t':t,'px':px},**k)
def home(n,t=0.0,**k): return fx(n,t,'hero_home',dy=-190,**k)
fan=[a for a in e['attacks'] if a['id']=='atk_skullbeak_fan'][0]['hits']
def ends(n): return [fx(n+'_out',at='hero_chest',on='HIT',behind=True),fx(n+'_hit',at='hero_chest',on='HIT'),fx(n+'_parry',at='hero_chest',on='PARRY'),home(n+'_miss',on='DODGE',behind=True)]
for k,h in enumerate(fan):
    h.pop('early',None); h.update(approach='path',path=ff.path(k))
    if k==0: h['early']=True
    r=round((ff.RELEASE_1-ff.HIT_1,ff.RELEASE_2-ff.HIT_2)[k],3); n='fan%d'%(k+1)
    h['fx']=[(fx('lift_gust',-0.86,px=3.31),fx('dust_puff',0.28,px=3.31,stays=True))[k],home(n+'_wake',round(r-0.07,3)),home(n+'_front',r,until='defence'),{'shake':([5,0.12],[8,0.18])[k]}]+ends(n)
dive=[a for a in e['attacks'] if a['id']=='atk_skullbeak_dive'][0]['hits']
def land(n): return [home(n+'_hit',on='HIT'),home(n+'_parry',on='PARRY')]
for k,h in enumerate(dive):
    for q in ('diveFrom','diveMs','early','march','reach'): h.pop(q,None)
    h.update(approach='path',path=sd.path(k))
    if k==0: h['early']=True
dive[0]['fx']=[fx('lift_gust',-0.90,px=3.31),home('dive1_wake',-0.10,stays=True),{'shake':[5,0.12]}]+land('dive1')
dive[1]['fx']=[home('dive2_wake',-0.10,stays=True),{'shake':[6,0.14]}]+land('dive2')
dive[2]['fx']=[home('dive_fall',-0.215,stays=True),fx('dive_crack',0.035,'hero_home',dx=34,dy=2,behind=True,stays=True),fx('ring_back',0.02,'hero_home',dx=6,dy=0,behind=True,stays=True),
  fx('dive_stones',0.035,'hero_home',dx=34,dy=2,stays=True),fx('ring_front',0.02,'hero_home',dx=6,dy=0,stays=True),{'shake':[12,0.24],'stop':0.06},home('dive3_out',on='HIT',behind=True)]+land('dive3')
# the file is laid out by hand: only the two "hits" lists are written anew, one hit a line
text=P.read_text()
for name,hits in (('fan',fan),('dive',dive)):
    a=text.index('"hits": [',text.index('"id": "atk_skullbeak_%s"'%name)); b=text.index('\n          ]',a)
    text=text[:a]+'"hits": [\n'+',\n'.join('            '+json.dumps(h,ensure_ascii=False) for h in hits)+text[b:]
assert json.loads(text)==d; P.write_text(text)
