"""wire_archer.py <project> [homing sky]: writes the reworked attacks of the archer into enemies.json (only the fx rows)"""
import json,sys,math
sys.argv=[sys.argv[0]]+sys.argv[1:]; q=sys.argv[1]+'/data/enemies.json'; raw=open(q).read(); D="res://assets/sprites/vfx/enemy_sunpiercer/"
def fx(i,at,t=0.0,**k): return dict({"id":D+i,"at":at,"t":t,"px":4.96},**k)
RING=(134.507,-35.962); CH=-190/4.96; B=(-12.0,CH+(RING[1]-CH)*-12.0/RING[0]); L=math.hypot(RING[0]-B[0],RING[1]-B[1]); v=L/.235; d=((RING[0]-B[0])/L,(RING[1]-B[1])/L); S=(B[0]-d[0]*v*.2,B[1]-d[1]*v*.2); pt=lambda z:round(z*4.96,1)
fly=lambda: fx("ember_fly","muzzle",-0.22,to="hero_chest",travel=0.22,past=0.16,aim=True,behind=True,until="defence")
def homing(h):
    f=h[0]['fx'][0]; h[0]['fx']=[f,fx("ember_line","hero_home",-0.22,behind=True,until="stagger",stays=True),fly(),
     fx("ember_past","cut",go=0.6,loop=True,behind=True,on="HIT"),fx("ember_pierced","hero_home",dy=-190,on="HIT"),{"shake":[6,0.14],"on":"HIT"},{"event":"arrow_through","t":0.0,"on":"HIT"},
     fx("ember_glance","hero_home",dx=66,dy=-200,on="PARRY"),fx("ember_fly","hero_home",dx=40,dy=-210,to="hero_home",to_dx=-640,to_dy=-560,travel=0.42,aim=True,on="PARRY"),
     fx("ember_past","cut",go=0.6,loop=True,behind=True,on="DODGE")]
    f=h[1]['fx'][0]; h[1]['fx']=[f,fx("ember_past","hero_home",-0.2,dx=pt(S[0]),dy=pt(S[1]),to="hero_home",to_dx=pt(RING[0]),to_dy=pt(RING[1]),travel=0.435,aim=True,loop=True,life=0.435,behind=True,stays=True),
     fx("ember_home","hero_home",0.235,dx=pt(RING[0]),dy=pt(RING[1]),stays=True),fx("ember_drawn","hero_home",dy=-190,on="HIT"),{"shake":[10,0.2],"on":"HIT"},{"event":"arrow_drawn","t":0.0,"on":"HIT"}]
def sky(h):
    up=(-.669,-.743); T0=(0,.45,1.05)
    for i in range(3):
        f=next(r for r in h[i]['fx'] if 'flare' in r); T=(-1.03,-.75,-.41)[i]; x=(0,-26,22)[i]
        rows=[fx("ember_fly","muzzle",round(T-T0[i],3),to="muzzle",to_dx=round(up[0]*1000,1),to_dy=round(up[1]*1000,1),travel=0.282,aim=True),f,
          fx("ember_fall","hero_home",-0.207,dx=x,behind=True,until="parry",stays=True),fx("ember_pinned","hero_home",dx=x,dy=-170,on="HIT"),{"shake":[6,0.14],"on":"HIT"},{"event":"arrow_burst","t":0.0,"on":"HIT"},
          fx("ember_split_v","hero_home",dx=x,dy=-262,on="PARRY"),{"shake":[4,0.1],"on":"DODGE"},{"event":"arrow_stone","t":0.0,"on":"DODGE"}]
        if i==0: rows=[{"dim":[0.45,0.5,3.4,0.5],"t":-1.6},fx("deadsun_hang","hero_home",-1.6,behind=True,until="relay")]+rows
        h[i]['fx']=rows
    fl=next(r for r in h[3]['fx'] if 'flare' in r)
    h[3]['fx']=[fl,fx("deadsun_fall","hero_home",-0.195,behind=True,until="relay",stays=True),fx("ember_heart","muzzle",-0.19,to="hero_chest",travel=0.19,past=0.16,aim=True,behind=True,until="defence"),
      fx("deadsun_struck","hero_home",dy=-190,on="HIT"),{"shake":[17,0.4],"t":0.055,"stays":True},{"event":"sun_burst","t":0.055,"stays":True},fx("ember_heart","cut",go=0.35,loop=True,behind=True,on="DODGE")]
for n in sys.argv[2:]:
    k=raw.index('"id": "atk_sunpiercer_%s"'%n); a=raw.rindex('{',0,k); A,e=json.JSONDecoder().raw_decode(raw[a:]); globals()[n](A['hits']); ind=len(raw[:a])-len(raw[:a].rstrip(' ')); raw=raw[:a]+json.dumps(A,ensure_ascii=False,indent=2).replace('\n','\n'+' '*ind)+raw[a+e:]
json.loads(raw); open(q,'w').write(raw)
