#!/usr/bin/env python3
"""Aldric's skills, basic, counter and ultimate (Task 20.178): every thing sounds like what it is. A longsword bites into plate, the tower shield shuts like a gate, towers fall, the hammer
strikes the anvil, his dead shout and march, swords scrape up out of stone, ash goes home on the wind. Whole recordings from Mixkit, hardly processed (art_src/hero_aldric/sound/mixkit/, not
in git: the licence forbids handing on the raw files; the list and how to get them back are in the README there), with one older CC0 scrape.

  <venv python> -I tools/audio/synth_aldric_skills.py <out> [wire]     (needs numpy and GStreamer; "wire" copies the files in and writes his layers in data/audio.json)
  then  python3 -I tools/audio/mono_import.py  once Godot has imported them

Times are real ms of the picture: a beat t in karma_fx.json is t * 1000 here. A critical blow holds the picture for a moment, so each skill is cut into a file a blow (CUTS) and AudioManager
waits with it (`held`). The owner's taste: heavy but clear, dry, no boots while he runs, a moment of silence before the biggest blow; only the counter may ring on.
synth_aldric.py keeps his parry, his entrance and the sounds of the cutscenes (`al_*`)."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; sys.path.insert(0,str(HERE))
import numpy as np, synth_althea as s
from synth_althea import take,N,SR
s.SOURCE=ROOT/'art_src/hero_aldric/sound/mixkit'
class Track:
    def __init__(t,cuts): t.cuts,t.items=cuts,[]
    def put(t,ms,x,g,lead):
        if ms<0: x=x[int(-ms*SR/1000):]; ms=0.0
        t.items.append((sum(1 for c in t.cuts if c<=ms+(-60 if lead else 60)),ms,x*g))
    def at(t,ms,x,g=1.0): t.put(ms,x,g,False)
    def by(t,ms,x,g=1.0): t.put(ms-len(x)*1000/SR,x,g,True)
def add(*xs):
    o=np.zeros(max(len(x) for x,_ in xs))
    for x,g in xs: o[:len(x)]+=x*g
    return o
def rise(x,p=1.4): return x*np.linspace(0,1,len(x))**p
def swing(d=.3,p=.8,g=1.0):
    """a long heavy blade through the air: faster and faster"""
    return rise(add((take(1476,.3-d*p if d*p<.3 else 0,.34,p,60,9000,.03,.03),1),(take(2604,.12,.12+d*p,p,70,3000,d*.5,.03),.6)),.9)*g
def steel(k=0,p=.85,tau=.16):
    """the edge goes into plate: the bite in front, the weight behind it, no ringing"""
    a,b={0:(2794,2765),1:(2764,2797),2:(2789,2765),3:(2763,2776),4:(2795,2794)}[k]
    f=.0 if a in(2764,2763) else .06
    return add((take(a,f,.75,p,55,10000,.001,.2,tau),1.0),(take(b,.06,.5,p*.95,90,9000,.001,.15,tau*.7),.6))
def shield(p=.75,tau=.13):
    """a tower shield: a thick plate, shut like a gate"""
    return add((take(2775,.0,.6,p,60,7000,.001,.2,tau),1.0),(take(2774,.03,.6,p*.9,60,6000,.001,.2,tau*.8),.55),(take(201,.14,.8,p*.85,60,3500,.001,.25,tau*1.3),.8))
def boom(d,p=1.0,tau=.16): return take(1690,.33,.33+d*p,p,40,1800,.003,d*.4,tau)
def crash(d,p=1.0,tau=.22):
    """stone struck, breaking up"""
    return add((take(1703,.03,.03+d*p,p,45,9000,.002,d*.4,tau),1),(take(2958,1.45,1.45+d*p,p,120,8000,.002,d*.4,tau*1.1),.7))
def rubble(d,p=1.0,a=4.3): return take(403,a,a+d*p,p,200,9000,.02,d*.7)
def stone(d,a=7.55,p=1.0,tau=.3): return take(3127,a,a+d*p,p,50,6000,.01,d*.4,tau)
def flame(d,a=.5,p=.9): return take(1333,a,a+d*p,p,60,6000,.08,d*.5)
def men(a,b,p=.8,at=.05,tl=.25):
    """his dead shout: many men's voices, low"""
    return add((take(459,a,b,p,120,6000,at,tl),1),(take(459,a+.6,b+.6,p*.82,100,4000,at*1.5,tl),.8),(take(2175,.12,.12+(b-a),p*.86,100,6000,at,tl),.55))
def tramp(a,d,p=1.0): return take(461,a,a+d*p,p,60,3000,.05,.05)
def basic(t):
    t.by(505,swing(.3,.85),.75); t.at(497,steel(0,.85,.17),1.25); t.at(500,boom(.3,1.2,.09),.5)
def shieldslam(t):
    t.by(520,swing(.26,.7),.45); t.at(517,shield(.8,.13),1.2); t.at(518,boom(.35,1.1,.1),.55)
    t.by(905,swing(.3,.62),.8)
    t.at(922,shield(.62,.2),1.4); t.at(922,take(2980,.17,.7,.62,60,6000,.001,.2,.16),.8); t.at(925,crash(.9,.95,.2),1.0); t.at(925,boom(.6,.85,.17),.9); t.at(1060,rubble(.5),.16)
def triple(t):
    t.at(160,flame(1.2,.4,.8),.3)
    t.by(550,swing(.24,.95),.6); t.at(545,take(2761,.0,.3,.8,60,9000,.001,.12),.9); t.at(547,steel(2,.88,.13),1.0); t.at(625,take(2799,.1,.32,.62,200,7000,.02,.08),.3)
    t.by(850,swing(.2,.75),.5); t.at(847,shield(.72,.13),1.25); t.at(850,boom(.35,1.0,.11),.6); t.at(905,stone(.32,7.6,1.05,.14),.6)
    t.by(1215,swing(.27,.45),.9)   # the hammer comes down, then nothing for a moment
    t.at(1300,take(2795,.08,1.0,.44,45,7000,.0005,.35,.24),1.7); t.at(1300,take(2980,.17,1.0,.4,45,4500,.0005,.35,.22),1.3); t.at(1300,take(201,.14,1.0,.4,45,2600,.001,.35,.24),1.5)
    t.at(1300,take(1687,.0,.7,.75,38,2500,.0005,.3,.2),1.7); t.at(1300,boom(.7,.62,.26),1.7); t.at(1300,take(1703,.03,.4,.7,50,5000,.001,.2,.12),.8)
    t.at(1438,crash(1.0,.85,.24),.95); t.at(1440,take(1342,.95,1.8,.85,60,8000,.01,.5,.3),.8); t.at(1445,boom(.7,.8,.18),.7); t.at(1690,stone(.4,7.6,.9,.16),.45); t.at(1720,rubble(.45),.14)
def warcry(t):
    t.at(150,men(.35,1.0,.78,.06,.3),1.15); t.at(172,boom(.5,.9,.14),.4)
    t.at(470,tramp(1.15,.42,1.15),.8)
    t.at(700,men(1.3,1.55,.86,.05,.1),.45); t.by(900,swing(.2,.8),.4)
    t.at(897,shield(.7,.15),1.35); t.at(900,boom(.4,.95,.12),.7)
    t.at(1035,shield(.92,.09),.65); t.at(1045,steel(3,.9,.09),.6); t.at(1010,men(1.7,1.95,.84,.03,.12),.5)
    t.by(1235,swing(.2,.75),.85)
    t.at(1252,steel(4,.72,.2),1.45); t.at(1257,crash(1.0,.85,.24),1.1); t.at(1257,boom(.7,.8,.18),.9); t.at(1450,stone(.4,7.6,.95,.15),.4); t.at(1480,rubble(.45),.14)
def ash(d,p=1.0): return take(2623,2.65-d*p,2.65,p,90,5000,d*.6,.06)   # it goes home to him on the wind
def ground(d=.25,p=.8): return take(2799,.08,.08+d*p,p,250,8000,.03,.05)   # the point dragged over stone
def spears(t,ms,n=6,step=26):
    for i in range(n): t.at(ms+i*step,steel((0,2,1)[i%3],1.05+.05*((i*5)%3),.055),.55+.05*(i%2))
def counter(t):
    t.at(0,steel(0,.74,.3),1.35); t.at(0,take(2795,.08,1.05,.72,60,9000,.0005,.45,.34),.75); t.at(0,take(2604,.35,1.0,.75,70,2200,.004,.5,.3),.35); t.at(0,boom(.6,.85,.2),.7)   # the blow of the basic attack, lower, and let ring (the owner)
def rend(t):
    t.at(175,ground(.33,.42),.45); t.by(525,swing(.24,.8),.8)
    t.at(535,steel(4,.8,.17),1.3); t.at(552,take(2776,.05,.6,.7,150,9000,.002,.2,.16),.8); t.at(560,crash(.7,1.05,.17),.8); t.at(560,boom(.45,.95,.13),.6); t.at(820,rubble(.4),.16)
def pierce(t):
    t.by(552,swing(.2,1.05),.55)
    t.at(545,take(2761,.0,.3,.72,60,9000,.001,.14),1.2); t.at(547,steel(2,.92,.1),.9); t.at(553,boom(.3,1.15,.09),.5)
    t.at(655,take(2799,.1,.3,.5,200,7000,.03,.05),.35)
    t.at(785,take(2776,.05,.55,.85,120,9500,.002,.2,.12),1.0); t.at(790,steel(1,.95,.1),.95)
def ram(t):
    t.by(462,swing(.32,.62),.7)
    t.at(457,shield(.62,.19),1.5); t.at(460,boom(.45,.9,.14),.8)
    t.at(530,take(530075,.35,.55,.75,120,5500,.03,.06),.6); t.at(530,stone(.24,7.6,1.2,.2),.5)
    t.by(727,swing(.16,.85),.5); t.at(722,shield(.8,.13),1.1); t.at(727,crash(.6,1.1,.15),.7)
    t.at(955,stone(.35,7.6,1.0,.14),.75); t.at(960,shield(1.05,.07),.35)
def combo(t):
    t.by(500,swing(.18,1.0),.4); t.at(497,take(833,.0,.5,.55,120,8000,.0005,.15,.08),.8); t.at(497,shield(1.0,.08),1.0)
    t.by(765,swing(.2,.9),.7); t.at(757,steel(0,.9,.13),1.15)
    t.by(1078,swing(.24,.85),.8)
    t.at(1082,take(2761,.0,.35,.62,55,9000,.001,.15),1.2); t.at(1084,steel(4,.78,.17),1.2); t.at(1090,crash(.7,1.0,.18),.8); t.at(1090,boom(.5,.9,.14),.7)
    t.at(1338,stone(.35,7.6,1.0,.14),.5)
def quake(t):
    t.by(552,swing(.24,.65),.5); t.at(557,shield(.66,.16),1.25); t.at(560,crash(.5,1.1,.14),.7)
    for i,ms in enumerate((610,680,755,830)): t.at(ms,stone(.3,(.05,4.9,7.55,.05)[i],1.15-.1*i,.12),.55+.1*i)
    t.at(620,rubble(.5),.16); t.by(1010,swing(.22,.62),.9)
    t.at(1050,steel(4,.7,.16),1.0); t.at(1062,crash(1.3,.72,.32),1.7); t.at(1062,take(1686,.0,.9,.8,40,2500,.001,.4,.25),1.2); t.at(1065,boom(.9,.72,.26),1.1); t.at(1330,rubble(.7),.2)
def bulwark(t):
    t.by(502,swing(.22,.75),.5); t.at(498,shield(.74,.14),1.25); t.at(500,boom(.35,1.0,.1),.55)
    t.at(772,shield(.56,.2),1.25)
    t.at(800,crash(.6,.95,.2),.55); t.at(820,take(3127,4.8,5.6,.85,50,5000,.08,.3),.75)
    for i,ms in enumerate((900,1015,1130)): t.at(ms,stone(.35,(7.55,.05,7.55)[i],.95-.07*i,.13),.95+.12*i); t.at(ms,take(201,.14,.6,.55-.03*i,50,2600,.001,.2,.1),.45)
    t.at(1290,rubble(.3),.1); t.by(1800,ash(.4,1.1),.6); t.at(1790,shield(.6,.13),.6)
def ironwall(t):
    t.by(520,swing(.24,.8),.75); t.at(515,steel(3,.82,.17),1.2); t.at(520,crash(.5,1.1,.13),.6); t.at(522,boom(.4,1.0,.11),.5)
    t.at(665,take(530075,.35,.55,.62,120,5000,.04,.1),.5)
    for i,ms in enumerate((945,985,1030)): t.at(ms,shield(.72-.05*i,.13),.95+.08*i)
    t.at(985,crash(.5,1.05,.13),.6)
    spears(t,1120); t.at(1130,boom(.4,1.0,.11),.55)
    t.at(1378,stone(.35,7.6,1.0,.13),.5); t.by(1790,ash(.32,1.2),.5); t.at(1780,shield(.7,.1),.45)
def collapse(t):
    t.at(170,take(3127,4.8,5.3,1.2,50,5000,.1,.2),.5)
    t.by(540,swing(.24,.72),.55); t.at(537,shield(.68,.14),1.2); t.at(540,boom(.35,1.0,.1),.5)
    t.by(800,rise(take(2958,.3,.55,1.05,60,6000,.05,.02)),.6); t.at(797,crash(.9,.85,.2),1.35); t.at(800,boom(.5,.85,.15),.7); t.at(960,rubble(.25),.12)
    t.by(1195,swing(.2,.6),.8)
    t.at(1236,steel(4,.75,.12),.8); t.at(1243,crash(1.4,.66,.36),1.9); t.at(1243,take(2958,1.4,2.7,.8,45,6000,.002,.6,.38),1.2); t.at(1245,boom(1.0,.68,.28),1.2); t.at(1430,stone(.5,7.6,.8,.2),.7); t.at(1600,rubble(.6),.2)
def heaven(t):
    t.by(555,swing(.24,.65),.45); t.at(557,shield(.66,.15),1.15); t.at(560,crash(.5,1.05,.14),.65)
    t.by(888,swing(.22,.78),.75); t.at(862,steel(0,.8,.15),1.2); t.at(890,crash(.5,1.0,.14),.55)
    for i,ms in enumerate((1040,1105,1165,1225,1290)): t.at(ms,take(2799,.1,.24,.62-.03*i,200,7500,.02,.05),.4+.03*i); t.at(ms+30,stone(.2,7.6,1.3-.06*i,.07),.4)   # their swords come up out of the floor
    t.at(1040,men(.5,.7,.7,.12,.12),.3)
    t.by(1445,swing(.2,.55),.95)
    t.at(1497,steel(4,.58,.28),1.7); t.at(1500,take(2980,.17,.9,.5,45,5000,.0005,.3,.18),1.0); t.at(1500,crash(1.1,.8,.24),1.35); t.at(1500,boom(.8,.72,.22),1.1)
    t.at(1770,crash(.6,1.0,.17),.7); t.at(1772,take(2623,2.35,3.3,1.0,90,4000,.01,.5,.3),.8); t.at(2125,stone(.4,7.6,.95,.15),.6)
def execute(t):
    t.at(20,take(2623,1.6,2.35,1.3,50,2500,.3,.15),.45); t.at(40,men(.5,1.0,.66,.25,.2),.3)
    t.by(960,swing(.26,.7),.55); t.at(957,shield(.66,.16),1.25); t.at(960,boom(.4,.95,.12),.6)
    t.by(1240,swing(.18,.9),.6); t.at(1237,steel(0,.85,.13),1.1)
    t.by(1610,swing(.24,.75),.75); t.at(1612,steel(3,.76,.16),1.2); t.at(1620,crash(.6,1.0,.15),.75)
    t.at(1720,men(.35,.75,.68,.12,.2),.95); t.at(1720,tramp(1.15,.6,.95),.5)
    for i,ms in enumerate((1870,1980,2090,2200)): t.at(ms,stone(.32,(7.55,.05)[i%2],1.0-.07*i,.12),.7+.1*i); t.at(ms+20,shield(.8-.05*i,.08),.35)
    t.by(2485,swing(.24,.42),1.1)   # the giant's sword; then silence
    t.at(2550,take(2795,.08,1.0,.46,45,8000,.0005,.35,.26),1.8); t.at(2550,steel(1,.6,.2),.9); t.at(2550,take(1687,.0,.8,.72,38,2500,.0005,.35,.24),1.5); t.at(2550,crash(1.3,.66,.34),1.6); t.at(2550,boom(1.0,.62,.3),1.5)
    t.at(2900,crash(.9,.85,.24),.85); t.at(2905,take(2623,2.35,3.4,.9,90,4000,.01,.6,.4),.8); t.at(3185,stone(.45,7.6,.9,.17),.55); t.at(3230,rubble(.5),.12)
CUTS=dict(counter=[],rend=[535],pierce=[545,785],ram=[460,722],combo=[500,757,1084],quake=[557,1055],bulwark=[500],ironwall=[517],collapse=[537,1240],heaven=[557,870,1497],execute=[957,1237,1615,2550],basic=[],shieldslam=[922],triple=[850,1300],warcry=[900,1252])
def colour(x):
    n=len(x)+N(.05); f=np.maximum(np.fft.rfftfreq(n,1/SR),1)
    return np.fft.irfft(np.fft.rfft(x,n)*np.interp(np.log2(f),np.log2([30,55,100,170,240,420,700,2500,6000,12000]),[.2,.75,1.15,1.0,.72,.72,1.1,1.25,.95,.5]),n)[:len(x)]
def make(n):
    t=Track(CUTS[n]); globals()[n](t); whole=np.zeros(max(int(ms*SR/1000)+len(x) for _,ms,x in t.items)); segs={}
    for k,ms,x in t.items: i=int(ms*SR/1000); whole[i:i+len(x)]+=x; segs.setdefault(k,[]).append((i,x))
    w=colour(whole); e=np.sqrt(np.convolve(w**2,np.ones(N(.05))/N(.05),'same')).max(); out=[]
    for k in sorted(segs):
        a=min(i for i,_ in segs[k]); o=np.zeros(max(i+len(x) for i,x in segs[k])-a)
        for i,x in segs[k]: o[i-a:i-a+len(x)]+=x
        o=np.tanh(colour(o)*(.42/e)*1.75); o*=min(1,.89/np.abs(o).max()); loud=np.nonzero(np.abs(o)>.004)[0]; o=o[:loud[-1]+1]; m=min(len(o)//3,N(.12)); o[-m:]*=np.linspace(1,0,m)**2; o[:N(.002)]*=np.linspace(0,1,N(.002)); out.append((round(a*1000/SR),o))
    return out
VOL=dict(basic=-3.0,counter=-2.0,rend=-1.0)
EARLY=15   # ms: a sound is heard about a frame after its delay ends
def wire(out,plan):
    import json,shutil
    p=ROOT/'data/audio.json'; a=json.loads(p.read_text(encoding='utf-8')); H=a['heroes']['hero_aldric_veyr']['skills']; D='assets/audio/sfx/heroes/hero_aldric_veyr/'
    for n,seg in plan.items():
        for f,ms in seg: shutil.copy(out/(f+'.wav'),ROOT/D); a['sounds'][f]={'file':'res://'+D+f+'.wav','volumeDb':VOL.get(n,0.0),'delayMs':0,'pitchVariance':0.02}
        if n=='counter': H['sk_aldric_counter']={k:{'layers':[{'key':seg[0][0],'delayMs':0}]} for k in ('impact','impactCrit')}
        else: H['sk_aldric_'+n]={'start':{'layers':[{'key':f,'delayMs':max(0,ms-EARLY)} for f,ms in seg]},'impact':'none'}
    p.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    if len(sys.argv)<2: print(__doc__); sys.exit(2)
    out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True); plan={}
    for n in CUTS:
        plan[n]=[]
        for k,(ms,x) in enumerate(make(n)): f=f'ad_{n}_{k+1}'; s.write_wav(out/(f+'.wav'),x); plan[n].append([f,ms])
    print({n:[ms for _,ms in v] for n,v in plan.items()})
    if 'wire' in sys.argv[2:]: wire(out,plan)
