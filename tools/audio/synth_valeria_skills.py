#!/usr/bin/env python3
"""Valeria's twelve skills and her ultimate: every cut is the owner's own recording (art_src/hero_valeria/sound/slpash_2.m4a, as `vv_slash`), and under it is what it cuts: plate, flesh of
stone, the floor. A real heart beats in the measured ones. Whole recordings from Mixkit, hardly processed (the folders of Aldric and Althea, art_src/hero_*/sound/mixkit/, not in git: the
licence forbids handing on the raw files), and a few older CC0 ones.

  <venv python> -I tools/audio/synth_valeria_skills.py <out> [wire] [only=nib,...]     (needs numpy and GStreamer; "wire" copies the files in and writes her layers in data/audio.json)
  then  python3 -I tools/audio/mono_import.py  once Godot has imported them

Times are real ms of the picture: a beat t in karma_fx.json is t * 1000 here. Each skill is cut into a file a blow (CUTS), for a critical blow holds the picture and AudioManager waits with it.
The owner's taste for her: deep, bursting, dry; no ringing metal, no chimes, no echo; the edge clearly in front, stone and bursts well under it ("sắc hơn"); near silence before the great blow. synth_valeria.py keeps her entrance, parry, basic, counter and change."""
import sys,wave as wavfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; sys.path.insert(0,str(HERE))
import numpy as np, synth_althea as s
from synth_althea import take,N,SR
OWN='assets/audio/sfx/heroes/hero_valeria_veyr/'
FOLDERS=[ROOT/'art_src'/p for p in ('hero_valeria/sound','hero_aldric/sound/mixkit','hero_althea/sound/mixkit','hero_aldric/sound','hero_althea/sound','enemy_sounds')]
_read=s.recording
def recording(i):
    if i not in s._cache:
        if isinstance(i,str):
            w=wavfile.open(str(ROOT/OWN/(i+'.wav'))); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768; s._cache[i]=x.reshape(-1,w.getnchannels()).mean(1)
        else: s.SOURCE=next(f for f in FOLDERS if (f/f'{i}.mp3').exists()); _read(i)
    return s._cache[i]
s.recording=recording
class Track:
    def __init__(t,cuts): t.cuts,t.items=cuts,[]
    def put(t,ms,x,g,lead):
        if ms<0: x=x[int(-ms*SR/1000):]; ms=0.0
        t.items.append((sum(1 for c in t.cuts if c<=ms+(-60 if lead else 60)),ms,x*g))
    def at(t,ms,x,g=1.0): t.put(ms,x,g,False)
    def by(t,ms,x,g=1.0): t.put(ms-len(x)*1000/SR,x,g,True)
    def cut(t,ms,p=1.0,g=1.0,tl=.5):   # the owner's cut: its edge falls on ms; over it the same edge once more, bright, and a steel tip of a few hundredths
        t.put(ms-125/p,take('vv_slash',.0,min(.998,.125+tl*p),p,70,15000,.004,.22),g*1.1,False)
        t.put(ms-70/p,take('vv_slash',.055,min(.6,.125+.16*p),p*1.12,1700,16000,.012,.1),g*.8,False)
        t.put(ms-6,take(2166,.092,.34,max(.8,p),1500,16000,.0006,.1,.055),g*.85,False)
def add(*xs):
    o=np.zeros(max(len(x) for x,_ in xs))
    for x,g in xs: o[:len(x)]+=x*g
    return o
def rise(x,p=1.4): return x*np.linspace(0,1,len(x))**p
def swing(d=.25,p=.75): return rise(take(2604,.12,.12+d*p,p,70,3000,d*.5,.03),.9)   # the weight of the arm in the air
def rush(d=.3,p=1.0): return rise(take(1143,.65-d*p,.65,p,70,6000,d*.4,.04),1.2)   # she shoots off
def bite(p=.8,tau=.09): return add((take(2761,.0,.35,p,55,7000,.001,.12,tau),1),(take(2765,.06,.4,p*.9,60,5000,.001,.12,tau*.8),.6))   # the edge goes in: dry
LOW=.5   # how much the breaking and the bursts may weigh against the edge (the owner: sharper)
def boom(d,p=1.0,tau=.14): return take(1690,.33,.33+d*p,p,40,1800,.003,d*.4,tau)*LOW*1.1
def crash(d,p=1.0,tau=.2): return add((take(1703,.03,.03+d*p,p,45,8000,.002,d*.4,tau),1),(take(2958,1.45,1.45+d*p,p,120,7000,.002,d*.4,tau*1.1),.7))*LOW
def edge(p=.7,tau=.09): return add((take(2166,.092,.45,p,1100,16000,.0006,.15,tau),1),(take('vv_slash',.1,.6,p,1200,15000,.002,.2,tau*1.6),.9))   # steel flying open, without the swing
def stone(d,a=7.55,p=1.0,tau=.14): return take(3127,a,a+d*p,p,50,6000,.004,d*.4,tau)
def rubble(d,p=1.0,a=4.3): return take(403,a,a+d*p,p,200,8000,.02,d*.7)
def heart(p=.8,g=1.0): return add((take(490,.0,.2,p,30,900,.002,.1),g),(np.concatenate([np.zeros(N(.27/p)),take(490,.27,.45,p,30,900,.004,.1)]),.7*g))
def gather(d,p=.7): return rise(add((take(2604,.1,.1+d*p,p,50,1600,d*.6,.05),1),(take(2623,2.65-d*p,2.65,p,60,2500,d*.6,.05),.5)),1.6)   # breath and air drawn in
def skid(d,p=.8): return take(530075,.35,.35+d*p,p,120,5000,.03,d*.6)
def split(d,p=.7,tau=.3): return add((take(3208,.0,d*p,p,50,6000,.002,d*.4,tau),1),(take(2958,1.4,1.4+d*p,p*.9,45,5000,.002,d*.4,tau),.9))   # something large comes apart

def nib(t):
    t.by(335,gather(.3,.8),.55)
    t.at(340,stone(.3,7.55,1.05,.1),.8); t.at(342,boom(.25,1.2,.07),.45); t.by(408,rush(.16,1.2),.7)
    t.cut(405,1.12,1.0,.4); t.at(405,bite(.78,.11),1.3); t.at(407,boom(.4,.95,.13),.9); t.at(410,crash(.5,1.15,.12),.6)
    t.at(430,skid(.28,.75),.45); t.at(560,rubble(.35),.12)
def barrage(t):
    t.by(240,gather(.22,.85),.5); t.at(243,stone(.25,7.55,1.1,.09),.6)
    t.cut(330,1.12,1.05,.4); t.at(332,bite(.92,.08),.9); t.at(334,crash(.4,1.2,.1),.65); t.at(334,boom(.3,1.1,.09),.5)
    t.by(600,swing(.14,.95),.4); t.cut(626,1.0,1.05,.4); t.at(628,bite(.84,.08),.95); t.at(630,crash(.45,1.1,.12),.75); t.at(630,boom(.3,1.0,.1),.55)
    t.by(930,gather(.24,.7),.65); t.at(932,stone(.25,7.55,.95,.1),.7); t.by(1000,rush(.14,1.0),.6)
    t.cut(1015,.84,1.35,.5); t.at(1016,bite(.7,.13),1.3); t.at(1018,crash(.9,.88,.22),1.2); t.at(1018,boom(.6,.8,.18),1.0); t.at(1120,stone(.3,.05,.95,.12),.5); t.at(1200,rubble(.45),.15)
def guillotine(t):
    t.at(70,stone(.18,7.6,1.2,.06),.35)
    t.by(200,swing(.12,1.0),.35); t.at(205,take(2774,.03,.4,.75,60,4500,.001,.12,.08),1.0); t.at(207,boom(.3,1.05,.09),.7)
    t.at(430,heart(.8),1.0); t.at(700,heart(.74)[:N(.16)],1.05)   # two beats, and nothing else
    t.by(835,swing(.1,.7),.55); t.cut(842,.78,1.4,.2)   # down: one cut, then dead still
    t.at(980,take(2795,.08,.8,.5,45,6000,.0005,.3,.2),1.5); t.at(980,bite(.6,.16),1.0); t.at(980,edge(.72,.12),1.5); t.at(980,crash(1.2,.74,.26),2.9); t.at(980,boom(.9,.66,.22),2.4); t.at(985,split(.8,.8,.24),.7)
    t.at(1200,stone(.4,7.6,.85,.15),.55); t.at(1290,rubble(.55),.2)
def execute(t):
    t.at(30,gather(.5,.55)[::-1],.4)
    t.by(612,gather(.12,.9),.4); t.at(603,stone(.25,7.55,1.0,.1),.7); t.by(700,rush(.13,1.15),.6)
    for k,(ms,p,g) in enumerate(((700,1.1,1.05),(1100,1.02,1.1),(1600,.94,1.2),(2250,.84,1.35))):   # his heart, and on it her cut; slower and deeper every time
        t.at(ms-6,heart(.92-.06*k),1.5); t.cut(ms,p,g,.42); t.at(ms+3,bite(.92-.07*k,.09+.01*k),1.0); t.at(ms+5,crash(.4+.08*k,1.15-.07*k,.11+.02*k),.65+.1*k); t.at(ms+5,boom(.35,1.0-.06*k,.11),.6+.07*k)
    t.at(2500,stone(.3,7.6,.95,.12),.6); t.by(3255,gather(.62,.5),.45)   # he comes down; she draws one breath, and his heart is still
    t.by(3290,swing(.1,.55),.6); t.cut(3300,.66,1.35,.13); t.at(3300,take(2630,3.6,3.85,.7,60,6000,.001,.12,.08),.8)   # the long cut; then not a sound while the world lies in two
    t.at(3880,take(2795,.08,1.0,.42,45,6000,.0005,.35,.26),1.8); t.at(3880,take(1687,.0,.9,.68,38,2500,.0005,.35,.26),1.6); t.at(3880,split(1.5,.62,.42),1.4); t.at(3880,edge(.62,.16),2.2); t.at(3880,crash(1.4,.64,.3),3.6); t.at(3880,boom(1.1,.58,.28),3.2)
    for k in range(4): t.cut(3965+42*k,1.15-.07*k,.7+.08*k,.3)   # and all four open, from the ankles up
    t.at(4190,crash(.9,.82,.24),1.1); t.at(4190,boom(.6,.75,.2),1.0); t.at(4195,stone(.4,.05,.85,.16),.7); t.at(4400,rubble(.7),.2)
def thrust(d=.12,p=1.3): return rise(take(1487,.0,min(1.0,d*p),p,250,9000,d*.4,.03),1.0)   # the point through the air: narrow
def wind(d,a=.2,p=1.0,at=.1): return take(1493,a,a+d*p,p,90,7000,at,d*.45)
def ashes(d,p=1.0): return add((take(403,4.2,4.2+d*p,p,500,9000,.02,d*.7),.6),(take(2604,.3,.3+d*p,p,70,3500,.02,d*.6),.8))   # dry ash thrown up in a sheet
def grip(p=.8): return add((take(2776,.05,.22,p,90,3500,.002,.08,.06),1),(take(2774,.03,.2,p*.8,60,2500,.001,.08,.06),.8))   # a steel hand shuts
def armour(p=.8,tau=.16): return add((take(2795,.08,.7,p,60,9000,.0005,.2,tau),1),(take(2775,.0,.6,p*.9,70,7000,.001,.2,tau),.8),(take(2765,.06,.4,p,90,9000,.001,.1,tau*.6),.6))   # plate gives way

def tendon(t):
    t.by(285,gather(.2,.85),.5); t.at(288,stone(.22,7.55,1.1,.08),.6); t.at(292,skid(.36,.85),.75)   # her knee over the stone
    t.cut(385,1.18,1.05,.35); t.at(387,bite(1.0,.06),.8); t.at(389,crash(.3,1.25,.08),.8)
    t.at(520,skid(.12,.7),.3); t.cut(635,1.04,1.2,.42); t.at(637,bite(.86,.08),1.0); t.at(639,crash(.45,1.05,.12),1.1); t.at(639,boom(.3,1.0,.1),.8); t.at(780,rubble(.3),.1)
def riposte(t):
    t.by(195,rush(.12,1.3),.45); t.at(200,take(2799,.1,.2,.8,300,8000,.004,.06),.5); t.at(200,grip(1.0),.55)   # the blade laid on his shoulder; then still
    t.by(495,gather(.2,.75),.45); t.at(500,stone(.25,7.55,1.05,.09),.7)
    t.cut(535,.96,1.3,.55); t.at(535,edge(.95,.08),.8); t.at(537,bite(.84,.09),1.0); t.at(540,crash(.45,1.1,.12),1.0); t.at(560,skid(.3,.7),.45)
def fang(t):
    t.by(118,rush(.08,1.3),.35); t.at(120,skid(.12,.9),.4); t.by(362,gather(.16,.8),.45)
    t.by(388,thrust(.13,1.1),.6); t.cut(390,1.2,.8,.2); t.at(390,edge(1.05,.05),.7); t.at(391,bite(.74,.12),1.5); t.at(393,crash(.5,1.0,.13),1.3); t.at(393,boom(.35,.9,.12),1.1)   # driven in from above
    t.at(520,take(2799,.1,.2,.5,150,4000,.02,.06),.35)
    t.cut(730,.9,1.35,.5); t.at(731,edge(.85,.1),.9); t.at(733,crash(.6,1.0,.15),1.4); t.at(733,boom(.4,.95,.12),.9)
    t.at(1095,stone(.35,.05,1.0,.12),1.0); t.at(1095,boom(.4,.8,.13),1.4); t.at(1200,rubble(.35),.1)   # he comes down
def storm(t):
    t.at(190,skid(.12,.9),.35); t.at(300,wind(1.15,.1,.8,.3),.28)
    for k,(ms,p,g) in enumerate(((318,1.1,1.1),(612,1.02,1.15),(884,.94,1.25))): t.cut(ms,p,g,.45); t.at(ms+2,bite(.95-.05*k,.07),.8); t.at(ms+4,crash(.35,1.2-.06*k,.09),.8+.15*k); t.at(ms+40,wind(.26,.3+.1*k,.9+.08*k,.04),.4+.06*k)
    t.by(1330,gather(.36,.6),.7)   # the storm drawn tight; a breath of nothing
    t.cut(1450,.72,1.5,.5); t.at(1450,edge(.66,.14),1.5); t.at(1450,armour(.6,.2),.8); t.at(1450,crash(1.2,.72,.26),2.9); t.at(1450,boom(.9,.66,.24),2.4); t.at(1455,split(.7,.8,.2),.5); t.at(1700,rubble(.55),.18)
def wave(t):
    t.by(258,swing(.1,1.0),.45); t.at(262,stone(.25,7.55,.95,.1),2.0); t.at(262,grip(.75),1.0); t.at(264,boom(.3,1.0,.1),2.2); t.at(268,ashes(.55,.9),1.5); t.at(290,rubble(.3),.18)   # the kick, and the ash goes over him
    t.by(655,rush(.17,1.0),.6); t.cut(688,.8,1.5,.55); t.at(688,edge(.78,.12),1.2); t.at(690,bite(.72,.12),1.2); t.at(692,crash(.8,.88,.2),2.0); t.at(692,boom(.55,.8,.17),1.6); t.at(730,ashes(.5,1.1),.4); t.at(860,rubble(.4),.12)
def breaker(t):
    t.by(268,swing(.12,.95),.5); t.by(333,thrust(.1,1.0),.6)
    t.at(335,edge(1.0,.05),.8); t.at(335,armour(.95,.09),1.1); t.at(337,boom(.25,1.1,.08),.7); t.at(352,take(2799,.1,.26,1.2,400,8000,.003,.1,.05),.4)   # it stands in his plate and shivers
    t.by(692,gather(.28,.7),.6); t.at(700,stone(.28,7.55,.95,.1),1.0); t.at(700,crash(.3,1.1,.09),.9); t.by(803,rush(.15,1.05),.8)
    t.cut(805,1.0,.9,.3); t.at(805,edge(.8,.1),1.2); t.at(805,armour(.66,.15),1.5); t.at(807,crash(.5,.95,.14),1.5); t.at(807,boom(.45,.85,.14),1.5); t.at(830,skid(.24,.62),.55)   # home, and she drives him on it
    t.at(1065,armour(.8,.17),1.3); t.at(1065,crash(.8,.9,.2),1.9); t.at(1065,take(1693,.0,.6,.9,120,8000,.001,.2,.14),.6); t.at(1230,rubble(.45),.14)   # the plate bursts
def lance(t):
    t.at(165,stone(.18,7.6,1.2,.07),.4)
    for k,ms in enumerate((170,275,370,455,535)): t.by(ms,thrust(.09,1.15+.05*k),.35); t.cut(ms,1.35+.05*k,.72+.05*k,.16); t.at(ms+2,wind(.12,.35,1.4,.01),.22)   # five thrusts, five edges left in the air
    t.by(820,gather(.25,.7),.65)
    t.at(862,stone(.25,7.55,.9,.1),.8); t.cut(880,.86,1.4,.5); t.at(880,edge(.75,.13),1.4); t.at(880,bite(.7,.13),1.2)
    for k in range(5): t.at(878+17*k,take(2166,.092,.3,1.25-.06*k,1300,16000,.0006,.08,.05),.55)
    t.at(883,crash(.8,.88,.2),2.1); t.at(883,boom(.55,.8,.17),1.7); t.at(1060,rubble(.4),.13)
def harvest(t):
    t.at(190,stone(.22,7.55,1.05,.08),.6); t.by(296,rush(.13,1.2),.55); t.at(300,grip(.8),1.2); t.at(302,boom(.2,1.1,.07),.5)   # by the throat
    t.by(466,swing(.13,.85),.6); t.cut(470,1.0,1.0,.3); t.at(470,edge(.85,.08),.9); t.at(471,bite(.68,.14),1.6); t.at(473,crash(.4,1.05,.11),1.0); t.at(473,boom(.35,.9,.11),1.0)
    for k,ms in enumerate((556,686,816)): t.at(ms,heart(.95-.05*k)[:N(.17)],.75); t.at(ms+25,wind(.2,.2+.1*k,.8,.06),.2)   # one Mark, one beat
    t.by(1090,gather(.24,.8),.5)
    t.at(1150,take(2775,.0,.6,.6,55,6000,.0005,.2,.15),1.2); t.at(1150,edge(.7,.13),1.2); t.at(1150,armour(.62,.16),.8); t.at(1150,crash(.9,.8,.22),2.5); t.at(1150,boom(.7,.72,.2),2.1); t.at(1400,rubble(.45),.14)   # her heel; off the sword he goes
def judgment(t):
    t.by(195,gather(.17,.9),.45); t.at(197,stone(.25,7.55,1.05,.09),.7); t.by(318,rush(.11,1.25),.5)
    t.cut(325,1.0,1.15,.4); t.at(326,bite(.9,.08),.9); t.at(328,crash(.45,1.05,.12),1.1); t.at(328,boom(.3,1.0,.1),.8)
    for k,ms in enumerate((570,720,860,990)): t.cut(ms,1.16+.07*k,1.05,.2); t.at(ms,edge(1.1+.05*k,.04),.55); t.by(ms,wind(.1,.4,1.3,.05),.35)   # she is the wind: four strokes, quicker and higher
    t.by(1250,gather(.2,.75),.5)
    t.cut(1330,.7,1.55,.55); t.at(1330,edge(.64,.15),1.8); t.at(1330,armour(.58,.2),.7); t.at(1385,crash(1.2,.7,.27),3.2); t.at(1385,boom(1.0,.62,.25),2.7); t.at(1388,split(.8,.8,.22),.6); t.at(1650,rubble(.6),.18)
# --- the parry and the scream of her change (`voice=A|B|C`, `parry=A|B|C`)
def grind(d=.22,p=.8,tau=.12): return take(2799,.08,.08+d*p,p,500,12000,.003,d*.5,tau)
def parry_a(t):   # steel bites steel: the bright edge in front, a short grind as she turns it off
    t.at(0,take(2166,.092,.34,1.05,1500,16000,.0005,.1,.05),1.2); t.at(0,take(2794,.06,.5,1.05,180,14000,.0005,.15,.09),1.3); t.at(0,take(2764,.0,.4,1.0,150,12000,.0005,.12,.07),.8); t.at(2,boom(.2,1.15,.06),.7); t.at(45,grind(.2,.9,.1),.6)
def parry_b(t):   # the blow stopped dead and thrown aside: weight under the edge, and her own cut carrying it away
    t.at(0,edge(.85,.07),1.0); t.at(0,take(2795,.08,.6,.72,60,12000,.0005,.2,.13),1.5); t.at(0,take(2789,.06,.5,.8,90,12000,.0005,.15,.1),.9); t.at(2,boom(.35,.85,.12),1.7); t.at(4,crash(.3,1.1,.08),.9); t.at(40,grind(.3,.6,.16),.7)
def parry_c(t):   # the same bite, and the blade sings on for a moment
    t.at(0,take(2166,.092,.34,1.0,1500,16000,.0005,.1,.05),1.0); t.at(0,take(2794,.06,1.1,.86,120,14000,.0005,.5,.3),1.2); t.at(0,take(2797,.0,1.0,.8,300,9000,.0005,.5,.34),.8); t.at(2,boom(.3,.95,.1),1.1); t.at(40,grind(.2,.8,.1),.45)
def scream(kind):
    """Her voice alone, two recordings of women: the first is hers, the second what answers out of the Pit. 0 = her mouth opens; the fire bursts at 140 ms."""
    HERS,DEMON=673427,333832; t=Track([])
    def hers(a,b,p,lo,hi,at,tl,tau=0.0): return take(HERS,a,b,p,lo,hi,at,tl,tau)
    def demon(a,b,p,lo,hi,at,tl,tau=0.0): return take(DEMON,a,b,p,lo,hi,at,tl,tau)
    t.by(135,rise(take(HERS,1.2,1.38,1.0,300,6000,.05,.02)[::-1],1.5),.4)
    def shape(x,*pts): n=np.arange(len(x))/SR; return x*np.interp(n,[a for a,_ in pts],[b for _,b in pts])
    if kind=='A':   # one blade of a scream: hers, high and torn; the demon tears out of it as it falls, and is gone
        t.at(140,shape(hers(.05,.98,1.0,250,14000,.004,.1),(0,1),(.18,1),(.5,.3),(.9,0)),1.7); t.at(150,shape(hers(.05,.98,1.06,1500,15000,.01,.1),(0,1),(.3,.6),(.8,0)),.8)
        x=((0,0),(.12,.35),(.3,1),(.42,.9),(.75,.35),(1.05,0)); t.at(370,shape(demon(.95,2.2,1.12,120,12000,.02,.1),*x),1.5); t.at(370,shape(demon(.95,2.0,.66,70,5000,.02,.1),*x),.8)
    elif kind=='B':   # it breaks in two: a woman's scream, a catch in the throat, then the thing under her voice screams back, louder
        t.at(140,shape(hers(.05,.5,1.0,250,14000,.004,.03),(0,.8),(.2,.8),(.36,.3),(.42,0)),1.3)
        x=((0,1),(.22,1),(.5,.5),(.8,.2),(1.1,0)); t.at(620,shape(demon(.95,2.15,1.0,80,13000,.006,.1),*x),1.9); t.at(622,shape(demon(.95,1.9,.6,60,5000,.012,.1),*x),1.2); t.at(626,shape(demon(.95,2.3,1.32,900,14000,.01,.1),*x),.8); t.at(620,boom(.5,.75,.16),1.6)
    else:   # both from the first instant, an octave apart; it climbs to its top and is cut off
        x=demon(.95,2.5,1.0,90,13000,.006,.1); n=len(x); x=np.interp(np.cumsum(np.linspace(.86,1.25,n)),np.arange(n),x,right=0.0); y=((0,.75),(.25,.55),(.7,1),(.92,1),(1.0,.3),(1.3,0))
        t.at(140,shape(x,*y),1.6); t.at(140,shape(hers(.05,.98,1.1,300,15000,.004,.1),(0,1),(.3,.7),(.8,0)),1.2); t.at(150,shape(demon(.95,1.75,.5,55,3500,.02,.1),*y),1.1)
    t.at(140,crash(.8,.8,.2),1.0); t.at(140,boom(.7,.7,.2),1.2)
    return t
def parry(t): (parry_a,parry_b,parry_c)['ABC'.index(PICK['parry'])](t)
def howl(t): t.items=scream(PICK['voice']).items
PICK=dict(parry='B',voice='C')   # the owner's choices
PLACE=dict(parry='vv_parry',howl='vv_howl')   # the names data/audio.json already knows
CUTS=dict(nib=[405],tendon=[385,635],barrage=[330,626,1015],riposte=[535],fang=[390,730],storm=[318,612,884,1450],wave=[688],breaker=[335,805],guillotine=[980],lance=[880],harvest=[470,1150],
    judgment=[325,570,720,860,990,1330],execute=[700,1100,1600,2250,3880],parry=[],howl=[])
def colour(x):
    n=len(x)+N(.05); f=np.maximum(np.fft.rfftfreq(n,1/SR),1)
    return np.fft.irfft(np.fft.rfft(x,n)*np.interp(np.log2(f),np.log2([30,50,95,170,240,420,700,2500,6000,12000]),[.2,.55,.9,.9,.75,.8,1.15,1.6,1.5,.9]),n)[:len(x)]
def make(n):
    t=Track(CUTS[n]); globals()[n](t); whole=np.zeros(max(int(ms*SR/1000)+len(x) for _,ms,x in t.items)); segs={}
    for k,ms,x in t.items: i=int(ms*SR/1000); whole[i:i+len(x)]+=x; segs.setdefault(k,[]).append((i,x))
    w=colour(whole); e=np.sqrt(np.convolve(w**2,np.ones(N(.05))/N(.05),'same')).max(); out=[]
    for k in sorted(segs):
        a=min(i for i,_ in segs[k]); o=np.zeros(max(i+len(x) for i,x in segs[k])-a)
        for i,x in segs[k]: o[i-a:i-a+len(x)]+=x
        o=np.tanh(colour(o)*(.42/e)*1.35); o*=min(1,.89/np.abs(o).max()); loud=np.nonzero(np.abs(o)>.004)[0]; o=o[:loud[-1]+1]; m=min(len(o)//3,N(.12)); o[-m:]*=np.linspace(1,0,m)**2; o[:N(.002)]*=np.linspace(0,1,N(.002)); out.append((round(a*1000/SR),o))
    return out
VOL=dict(nib=-2.5,riposte=-2.5,tendon=-2.0,wave=-1.5,fang=-1.0,breaker=-1.0,barrage=-1.0)   # a cheap skill stays under the great ones
EARLY=15   # ms: a sound is heard about a frame after its delay ends
def wire(out,plan):
    import json,shutil
    p=ROOT/'data/audio.json'; a=json.loads(p.read_text(encoding='utf-8')); H=a['heroes']['hero_valeria_veyr']['skills']
    for n,seg in plan.items():
        if n in PLACE: shutil.copy(out/(PLACE[n]+'.wav'),ROOT/OWN); continue
        for f,ms in seg: shutil.copy(out/(f+'.wav'),ROOT/OWN); a['sounds'][f]={'file':'res://'+OWN+f+'.wav','volumeDb':VOL.get(n,0.0),'delayMs':0,'pitchVariance':0.02}
        H['sk_valeria_'+n]={'start':{'layers':[{'key':f,'delayMs':max(0,ms-EARLY)} for f,ms in seg]},'impact':'none'}
    p.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    if len(sys.argv)<2: print(__doc__); sys.exit(2)
    out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True); plan={}; only=[x[5:].split(',') for x in sys.argv if x.startswith('only=')]
    for x in sys.argv:
        if x[:6] in('parry=','voice='): PICK[x[:5]]=x[6:]
    for n in CUTS:
        if only and n not in only[0]: continue
        plan[n]=[]
        for k,(ms,x) in enumerate(make(n)): f=PLACE.get(n,f'va_{n}_{k+1}'); s.write_wav(out/(f+'.wav'),x); plan[n].append([f,ms])
    print({n:[ms for _,ms in v] for n,v in plan.items()})
    if 'wire' in sys.argv[2:]: wire(out,plan)
