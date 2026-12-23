"""wire.py: the Lantern Warlock's entry of the demo copy's data/enemies.json"""
import json
V="res://assets/sprites/vfx/enemy_lantern_warlock/"; PX=4.96
def fx(i,at,t,**k): return dict({"id":V+i,"at":at,"t":t,"px":PX},**k)
def hit(cue,imp,mult,parry,clip,f,**k): return dict({"telegraphCueMs":cue,"impactTimeMs":imp,"damageMultiplier":mult,"canParry":parry,"canDodge":True,"statusEffect":None,"clip":clip,"fx":f},**k)
GRASP={"id":"atk_warlock_grasp","name":"Demon Grasp","intentIcon":"UNBLOCKABLE","phase":1,"weight":20,"approach":"none","hits":[hit(480,1500,1.2,False,"atk_wgrasp",[
 fx("soul_spill","under_lamp",-0.88),{"shake":[5,0.12],"t":-0.88},fx("soul_run","under_lamp",-0.84,to="hero_ground",travel=0.34,loop=True,life=0.34),
 fx("hell_seal","hero_home",-0.52,behind=True,stays=True),fx("grasp_back","hero_home",-0.44,behind=True,stays=True),fx("grasp_front","hero_home",-0.44,stays=True),{"shake":[5,0.14],"t":-0.28,"stays":True},
 {"shake":[11,0.22],"t":0.0,"stays":True},fx("grasp_crush","hero_chest",0.0,on="HIT")],graveDodge="clear")]}
def ends(): return [fx("imp_rake","hero_home",0.0,on="HIT"),fx("imp_cut","hero_home",0.0,on="PARRY"),fx("imp_miss","hero_home",0.0,on="DODGE")]
IMPS={"id":"atk_warlock_imps","name":"Imp Rush","intentIcon":"COMBO_2","phase":1,"weight":20,"approach":"none","hits":[
 hit(500,1450,0.6,True,"atk_wimps_1",[fx("imp_one","hero_home",-0.8,until="defence"),{"shake":[4,0.1],"t":0.0}]+ends(),graveDodge="leap"),
 hit(1700,2200,0.8,True,"atk_wimps_2",[fx("imp_two","hero_home",-1.55,until="defence"),{"shake":[6,0.14],"t":0.0}]+ends(),graveDodge="leap")]}
def two(n,tag,t,**k): return [fx("gate_arm%d%s_back"%(n,tag),"hero_home",t,behind=True,**k),fx("gate_arm%d%s"%(n,tag),"hero_home",t,**k)]
def arm(n): return two(n,"",t=-0.5,until="defence")+two(n,"_on",t=0.0,on="HIT")+[fx("gate_crater","hero_home",0.12,behind=True),{"shake":[14,0.28],"t":0.12},{"shake":[12,0.24],"t":0.0,"on":"DODGE"},fx("grasp_crush","hero_chest",0.0,on="HIT")]+two(n,"_on",t=0.0,on="DODGE")+[fx("gate_crater","hero_home",0.0,behind=True,on="DODGE")]+two(n,"_off",t=0.0,on="PARRY")
GATE={"id":"atk_warlock_gate","name":"Hellgate","intentIcon":"COMBO_3","phase":1,"weight":20,"approach":"none","hits":[
 hit(500,1750,0.5,True,"atk_wgate_1",[fx("hellgate","hero_home",-1.3,behind=True,until="stagger"),{"shake":[6,0.3],"t":-1.12}]+arm(1),graveDodge="clear"),
 hit(2050,2450,0.5,True,"atk_wgate_2",arm(2),graveDodge="clear"),
 hit(2850,3550,1.0,False,"atk_wgate_3",[fx("hell_breath_far","hero_home",-0.24,behind=True,stays=True,until="stagger"),fx("hell_breath","hero_home",-0.24,stays=True,until="stagger"),{"shake":[12,0.5],"t":-0.02,"stays":True},fx("grasp_crush","hero_chest",0.0,on="HIT")],graveDodge="clear")]}
ATK=[GRASP,IMPS,GATE]
if __name__=="__main__":
    import sys; p=sys.argv[1]; s=open(p,encoding='utf-8').read(); i=s.rindex('{',0,s.index('"id": "enemy_lantern_warlock"')); d=0
    for j in range(i,len(s)):
        d+=(s[j]=='{')-(s[j]=='}')
        if d==0: break
    e=json.loads(s[i:j+1]); e["attacks"]=ATK; s=s[:i]+json.dumps(e,ensure_ascii=False)+s[j+1:]; json.loads(s); open(p,'w',encoding='utf-8').write(s); print("attacks",[a["name"] for a in ATK])
