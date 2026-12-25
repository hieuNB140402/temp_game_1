"""Bloodmail's attacks, as data/enemies.json holds them. The effect sheets carry whatever has left the body (the arm, the armour, the knight of blood); "event" only plays the sound of a blow that landed."""
X="res://assets/sprites/vfx/enemy_bloodmail/"
def fx(i,at,t,**k): return dict({"id":X+i,"at":at,"t":t,"px":4.96},**k)
A=[{"id":"atk_bloodmail_loose","name":"The Loose Arm","intentIcon":"COMBO_2","phase":1,"weight":20,"reach":330,"hits":[
 {"telegraphCueMs":450,"impactTimeMs":1150,"damageMultiplier":0.5,"canParry":True,"canDodge":True,"statusEffect":None,"clip":"atk_loose_1","approach":"march","early":True,"march":[[-0.98,0.0],[-0.66,1.0]],
  "fx":[{"flare":"ff8a60","at":"stump","t":-0.36,"size":80},{"shake":[3,0.08],"t":-0.14},fx("arm_out","base",-0.14),fx("arm_hang","base",-0.14,behind=True),fx("arm_wound","hero_home",0.0,on="HIT"),{"shake":[8,0.16],"t":0.0}]},
 {"telegraphCueMs":1450,"impactTimeMs":1920,"damageMultiplier":0.7,"canParry":True,"canDodge":True,"statusEffect":None,"clip":"atk_loose_2",
  "fx":[{"flare":"ff8a60","at":"hero_home","dx":-190,"dy":-215,"t":-0.24,"size":70},fx("arm_back","base",-0.1),fx("arm_wound_2","hero_home",0.0,on="HIT"),{"shake":[13,0.24],"t":0.0}]}]},
{"id":"atk_bloodmail_fitting","name":"A Fitting","intentIcon":"UNBLOCKABLE","phase":1,"weight":20,"approach":"none","hits":[
 {"telegraphCueMs":500,"impactTimeMs":1300,"damageMultiplier":1.1,"canParry":False,"canDodge":True,"statusEffect":None,"graveDodge":"clear","clip":"atk_fitting",
  "fx":[{"shake":[4,0.1],"t":-0.96},{"dim":[0.45,0.3,0.75,0.35],"t":-0.72},fx("suit_back","base",-0.72,behind=True,stays=True),fx("suit","base",-0.72,stays=True),fx("suit_wound","hero_home",0.0,on="HIT"),{"shake":[16,0.28],"t":0.0}]}]},
{"id":"atk_bloodmail_filled","name":"Night of the Filling","intentIcon":"COMBO_3","phase":1,"weight":20,"approach":"none","hits":[
 {"telegraphCueMs":500,"impactTimeMs":1250,"damageMultiplier":0.4,"canParry":True,"canDodge":True,"statusEffect":None,"clip":"atk_filled_1",
  "fx":[{"dim":[0.4,0.5,2.7,0.6],"t":-0.8},fx("filled_back","base",-0.83,behind="enemy",stays=True,until="stagger"),fx("filled","base",-0.83,stays=True,until="stagger"),{"shake":[6,0.4],"t":-0.6},fx("arm_wound","hero_home",0.0,on="HIT"),{"shake":[10,0.18],"t":0.0}]},
 {"telegraphCueMs":1450,"impactTimeMs":1750,"damageMultiplier":0.4,"canParry":True,"canDodge":True,"statusEffect":None,"clip":"atk_filled_2",
  "fx":[fx("arm_wound_2","hero_home",0.0,on="HIT"),{"shake":[11,0.2],"t":0.0}]},
 {"telegraphCueMs":2300,"impactTimeMs":3600,"damageMultiplier":1.0,"canParry":False,"canDodge":True,"statusEffect":None,"graveDodge":"clear","clip":"atk_filled_3",
  "fx":[{"dim":[0.35,0.5,0.5,0.25],"t":-0.95},fx("filled_floor","hero_home",-0.01),fx("suit_wound","hero_home",0.02,on="HIT"),{"shake":[22,0.38],"t":0.0}]}]}]
for a in A:
    for i,h in enumerate(a["hits"]): h["fx"].append({"event":"blood_cut" if h["canParry"] else "blood_through","t":0.0,"on":"HIT"})
