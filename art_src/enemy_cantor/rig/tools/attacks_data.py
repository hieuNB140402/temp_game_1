"""wire.py <enemies.json>: the Eclipse Cantor's attacks in the demo copy's data"""
import json,sys
V="res://assets/sprites/vfx/enemy_eclipse_cantor/"; PX=4.96
def fx(i,at,t,**k): return dict({"id":V+i,"at":at,"t":t,"px":PX},**k)
def hit(cue,imp,mult,parry,clip,f,**k): return dict({"telegraphCueMs":cue,"impactTimeMs":imp,"damageMultiplier":mult,"canParry":parry,"canDodge":True,"statusEffect":None,"clip":clip,"fx":f},**k)
def blade(n): return [fx("verse_blade_%d"%n,"moon",-0.3,to="hero_home",to_dx=45,to_dy=-190,travel=0.3,aim=True,loop=True,life=0.62,until="defence"),fx("verse_cut","hero_home",0.0,on="HIT"),fx("verse_split","hero_home",0.0,dx=36,on="PARRY"),fx("verse_pass_%d"%n,"hero_home",0.0,dx=45,behind=True,on="DODGE"),{"shake":[4+2*n,0.1+0.03*n],"t":0.0}]
VERSE={"id":"atk_cantor_verse","name":"Broken Verse","intentIcon":"COMBO_2","phase":1,"weight":20,"approach":"none","hits":[hit(480,1400,0.5,True,"atk_cverse_1",blade(1)),hit(1650,2080,0.7,True,"atk_cverse_2",blade(2))]}
FALL={"id":"atk_cantor_fall","name":"Fallen Moon","intentIcon":"UNBLOCKABLE","phase":1,"weight":20,"approach":"none","hits":[hit(500,1600,1.1,False,"atk_cfall",[
 fx("fall_back","hero_home",-1.0,behind=True,stays=True),fx("fall_front","hero_home",-1.0,stays=True),{"shake":[14,0.3],"t":0.0,"stays":True},fx("verse_hit","hero_chest",0.0,on="HIT",flip=True)],graveDodge="clear")]}
def piece(n,dx,dy): return [fx("ecl_shard_%d"%n,"base",-0.35,dx=dx,dy=dy,to="hero_home",to_dx=40,to_dy=-190,travel=0.35,loop=True,life=0.65,until="defence"),fx("ecl_burst","hero_home",0.0,on="HIT"),fx("ecl_break","hero_home",0.0,dx=36,on="PARRY"),fx("ecl_pass_%d"%n,"hero_home",0.0,dx=40,behind=True,on="DODGE"),{"shake":[6,0.14],"t":0.0}]
ECLIPSE={"id":"atk_cantor_eclipse","name":"Total Eclipse","intentIcon":"COMBO_3","phase":1,"weight":20,"approach":"none","hits":[
 hit(500,1600,0.4,True,"atk_cecl_1",[fx("ecl_moon","base",-1.2,behind="enemy",until="stagger",stays=True),{"dim":[0.38,0.5,2.6,0.5],"t":-1.0}]+piece(1,-75,-350)),
 hit(1850,2280,0.4,True,"atk_cecl_2",piece(2,-85,-240)),
 hit(2700,3700,1.0,False,"atk_cecl_3",[fx("ecl_pour_back","hero_home",-1.1,behind=True,stays=True,until="stagger"),fx("ecl_pour","hero_home",-1.1,stays=True,until="stagger"),{"shake":[16,0.45],"t":0.0,"stays":True},fx("verse_hit","hero_chest",0.0,on="HIT",flip=True)],graveDodge="clear")]}
ATK=[VERSE,FALL,ECLIPSE]
if __name__=="__main__":
    p=sys.argv[1]; j=json.load(open(p,encoding="utf-8")); L=j if isinstance(j,list) else j["enemies"]
    next(e for e in L if e["id"]=="enemy_eclipse_cantor")["attacks"]=ATK; json.dump(j,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1); print([a["name"] for a in ATK])
