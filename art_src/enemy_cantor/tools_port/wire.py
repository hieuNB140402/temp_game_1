"""wire.py <enemies.json>: the Black Tide Caller (enemy_eclipse_cantor): writes his attacks.
OLD since Task 20.183: the effects of his attacks were changed in enemies.json itself; running this brings back sheets that are gone."""
import json,sys
V="res://assets/sprites/vfx/enemy_eclipse_cantor/"; PX=4.96
def fx(i,at,t,**k): return dict({"id":V+i,"at":at,"t":t,"px":PX},**k)
def hit(cue,imp,mult,parry,clip,f,**k): return dict({"telegraphCueMs":cue,"impactTimeMs":imp,"damageMultiplier":mult,"canParry":parry,"canDodge":True,"statusEffect":None,"clip":clip,"fx":f},**k)
EV={1:"wave_break",2:"wave_break_big"}
def wave(n): return [fx("wave_%d"%n,"hero_home",-0.45,until="defence"),fx("wave_crash_%d"%n,"hero_home",0.0,event=EV[n],on="HIT"),fx("wave_split_%d"%n,"hero_home",0.0,event=EV[n],on="PARRY"),fx("wave_pass_%d"%n,"hero_home",0.0,event=EV[n],behind=True,on="DODGE"),{"shake":[5+3*n,0.12+0.05*n],"t":0.0}]
PATH=[[-1.08,562],[-0.62,592],[-0.42,470],[-0.1,455],[0.2,462],[0.42,470],[0.75,520],[1.15,562]]
VERSE={"id":"atk_cantor_verse","name":"Rising Tide","intentIcon":"COMBO_2","phase":1,"weight":20,"approach":"none","hits":[hit(480,1400,0.5,True,"atk_ctide_1",wave(1),early=True,path=PATH),hit(1650,2080,0.7,True,"atk_ctide_2",wave(2))]}
UPATH=[[-1.35,562],[-1.12,530],[-0.6,585],[-0.48,585],[-0.28,535],[-0.06,600],[0.3,592],[0.9,562]]
FALL={"id":"atk_cantor_fall","name":"Undertow","intentIcon":"UNBLOCKABLE","phase":1,"weight":20,"approach":"none","hits":[hit(500,1600,1.1,False,"atk_cunder",[
 fx("under_ebb","hero_home",-1.25,stays=True),fx("under_wave","hero_home",-0.6,stays=True),{"shake":[14,0.3],"t":0.16,"stays":True}],graveDodge="fore",early=True,path=UPATH)]}
MPATH=[[-1.45,562],[-1.2,562],[-0.65,592],[-0.55,596],[-0.41,560],[0.1,560],[0.42,582],[1.1,582],[1.75,612],[1.86,612],[2.06,520],[2.5,520],[3.0,562]]
def small(): return [fx("wave_1","hero_home",-0.45,until="defence"),fx("wave_crash_1","hero_home",0.0,event="wave_break",on="HIT"),fx("wave_split_1","hero_home",0.0,event="wave_break",on="PARRY"),fx("wave_pass_1","hero_home",0.0,event="wave_break",behind=True,on="DODGE"),{"shake":[6,0.14],"t":0.0}]
ECLIPSE={"id":"atk_cantor_eclipse","name":"Moontide","intentIcon":"COMBO_3","phase":1,"weight":20,"approach":"none","hits":[
 hit(500,1600,0.4,True,"atk_cmoon_1",[fx("moon_big","base",-1.2,behind="enemy",until="stagger",stays=True),{"dim":[0.42,0.5,2.7,0.6],"t":-1.1},fx("moon_sea","hero_home",-1.2,until="stagger",stays=True)]+small(),early=True,path=MPATH),
 hit(1850,2280,0.4,True,"atk_cmoon_2",small()),
 hit(2700,3700,1.0,False,"atk_cmoon_3",[fx("moon_wall","hero_home",-0.55,behind="enemy",stays=True,until="stagger"),{"shake":[18,0.45],"t":0.16,"stays":True}],graveDodge="over")]}
ATK=[VERSE,FALL,ECLIPSE]
if __name__=="__main__":
    p=sys.argv[1]; j=json.load(open(p,encoding="utf-8")); L=j if isinstance(j,list) else j["enemies"]
    next(e for e in L if e["id"]=="enemy_eclipse_cantor")["attacks"]=ATK; json.dump(j,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1); print([a["name"] for a in ATK])
