#!/usr/bin/env python3
"""Althea's skills, basic, counter and ultimate (Task 20.175): every thing sounds like what it is. A meteor is a meteor, a cut a cut, a chain a chain, glass breaks, the moon is a far
choir under a silver shimmer. Whole recordings from Mixkit, hardly processed (art_src/hero_althea/sound/mixkit/, not in git: the licence forbids handing on the raw files; the list and how
to get them back are in the README there), with the chain, scrape and stone of the older CC0 set.

  <venv python> -I tools/audio/synth_althea_skills.py <out> [wire]     (needs numpy and GStreamer; "wire" copies the files in and writes her layers in data/audio.json)
  then  python3 -I tools/audio/mono_import.py  once Godot has imported them

Times are real ms of the picture: the effect layers run on real time (a hit-stop does not move them), so a beat t in karma_fx.json is t * 1000 here. The recipes hold the older clock, WARP
brings each to the picture. A critical blow holds the picture for a moment, so each skill is cut into a file a blow (CUTS) and AudioManager waits with it (`held`)."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; sys.path.insert(0,str(HERE))
import numpy as np, synth_althea as s
from synth_althea import take,back,darken,band,N,SR
s.SOURCE=ROOT/'art_src/hero_althea/sound/mixkit'
STAFF,STONE,CHAIN,CHAIN2,SCRAPE=321477,513694,536737,167917,530075
WARP=dict(judgement=[(325,325),(567,575),(733,742),(1117,990),(1500,1380)],sovereign=[(325,325),(567,583),(667,667),(817,833),(917,917),(1150,1117),(1230,1197)],
 shackle=[(660,660),(735,730),(930,917),(1230,1217)],mirror=[(110,110),(388,400),(395,405),(512,500),(700,690)],basic=[(190,205),(500,512),(530,540)],counter=[(0,0),(1,1)],spark=[(0,0),(1,1)],
 aegis=[(265,275),(300,300),(762,735),(770,742)],moonmark=[(333,333),(478,458),(530,512),(545,542),(596,595),(667,600)],lash=[(503,500),(650,667),(655,672),(880,857),(975,872),(1017,917)],
 mend=[(0,0),(1,1)],rift=[(333,333),(525,541),(567,583),(667,667),(775,791),(817,833),(875,875),(917,917),(1100,930)],renewal=[(0,0),(1,1)],
 crucible=[(325,325),(829,840),(1290,1075),(1317,1083),(1640,1400),(1650,1735)],execute=[(325,325),(525,538),(567,580),(675,688),(717,730),(808,818),(850,860),(941,948),(983,990),(1075,1078),(1117,1120),(1333,1250),(1610,1605),(1633,1620),(1850,1835),(2230,2230)],shard=[(0,0),(1,1)])
CUTS=dict(judgement=[575,742,990],sovereign=[583,667,833,917,1167],shackle=[667,917],mirror=[400,500],basic=[530],counter=[733],spark=[717],aegis=[735],moonmark=[503,587],lash=[500,667,917],mend=[800],
 rift=[583,667,833,917],renewal=[667],crucible=[417,667,833,1083,1735],execute=[580,730,860,990,1120,1250,1620],shard=[])   # where a new file begins: a critical blow holds the picture, and what follows must wait with it
class Track:
    def __init__(t,L,n): t.L,t.n,t.items=L,n,[]
    def when(t,ms):
        w=WARP[t.n]; x,y=zip(*w)
        if len(w)<3 and x[0]==0: return ms
        return ms+y[0]-x[0] if ms<x[0] else ms+y[-1]-x[-1] if ms>x[-1] else float(np.interp(ms,x,y))
    def put(t,ms,x,g,lead):
        if ms<0: x=x[int(-ms*SR/1000):]; ms=0.0
        seg=sum(1 for c in CUTS[t.n] if c<=ms+(-60 if lead else 60)); t.items.append((seg,ms,x*g))
    def at(t,ms,x,g=1.0): t.put(t.when(ms),x,g,False)
    def by(t,ms,x,g=1.0): t.put(t.when(ms)-len(x)*1000/SR,x,g,True)   # it ends there
def rise(x,p=1.6): return x*np.linspace(0,1,len(x))**p
def tap(): 
    o=np.zeros(N(.35)); a=take(STAFF,0,.3,.75,tail=.2); b=take(STONE,.09,.4,.7,hi=5000,tail=.2); o[:len(a)]+=a[:len(o)]*.8; b=b[:len(o)]; o[:len(b)]+=b*.6; return o
def moon(d,p=.84,at=.12,tl=.5,bright=5200):
    """moonlight: a far choir and a silver shimmer over it"""
    a=darken(take(658,.0,d*p,p,150,9000,at,tl),bright,1800,.6); b=take(2581,.5,.5+d*.8,.8,300,6500,at,tl); n=min(len(a),len(b)); return a[:n]*.9+b[:n]*.45
def blade(kind=0,p=1.0):
    """a cut: the air split, then the edge going through"""
    if kind==0: x=take(2166,.0,.55,p,90,11000,.004,.3,.16)
    elif kind==1: x=take(2158,.0,.45,p,90,11000,.004,.2,.2)
    else: x=take(2793,.02,.7,p,90,10000,.006,.35,.2)
    a=take(1487,.0,.26,p,100,12000,.004,.1); o=x.copy(); n=min(len(a),len(o)); o[:n]+=a[:n]*.7; return o
def whoosh(d,p=1.0): return take(2604,.15,.15+d*p,p,70,7000,d*.45,d*.4)
def boom(d,p=1.0): return take(1690,.33,.33+d*p,p,40,3500,.004,d*.5,d*.3)
def meteor(d,p,g=1.0):
    """a burning stone coming down: its whistle and its fire, nearer and nearer"""
    a=take(3024,.0,d*p+.02,p,150,9000,.03,.01); b=take(1337,2.0,2.0+d,1.0,60,5000,.03,.01); n=min(len(a),len(b),N(d)); return rise(a[:n]*.8+b[:n]*.9,1.3)*g
def crash(d,p=1.0):
    """stone on stone: it strikes, breaks up, the ground gives way"""
    a=take(1703,.03,.03+d*p,p,38,9000,.002,d*.5,d*.25); b=take(2958,.0,d*p,p,120,8000,.002,d*.5,d*.3); n=min(len(a),len(b)); return a[:n]+b[:n]*.6
def pebbles(a,b,p=1.0): return take(400,a,b,p,200,9000,.01,.15)
def glass_break(p=1.0):
    a=take(759,.0,1.1,p,150,12000,.001,.5); b=take(1693,.0,1.0,p,200,10000,.001,.5); n=min(len(a),len(b)); return a[:n]+b[:n]*.6
def judgement(t):
    t.at(325,tap(),.5); t.at(320,moon(.9),.35)
    t.by(567,meteor(.25,1.5),.5); t.at(565,crash(.6,1.4),.42)
    t.by(733,meteor(.2,1.3),.5); t.at(731,crash(.65,1.25),.5)
    t.by(1117,meteor(.36,.85),.85); t.at(1113,crash(1.5,.85),1.7); t.at(1113,boom(1.1,.8),.9)
    t.at(1500,pebbles(2.45,3.4,.9),.28)
def sovereign(t):
    t.at(325,tap(),.5); t.at(320,moon(1.0,.78,.2,.3),.5)
    for i,(ms,k,p) in enumerate(((567,1,1.15),(667,2,1.1),(817,1,1.0),(917,0,1.0))): t.at(ms-45,blade(k,p),.7+.05*i)
    t.by(1195,whoosh(.3,.9),.9)
    t.at(1150,blade(0,.72),1.3); t.at(1160,blade(1,.7),.9); t.at(1200,boom(1.1,.8),1.1); t.at(1215,moon(1.5,.7,.05,1.2),.55); t.at(1230,take(1693,.0,1.2,.8,250,9000,.004,.7),.35)
def shackle(t):
    t.at(258,tap(),.6)
    t.at(330,take(CHAIN,.0,.4,.9,120,9000,.02,.08),.9); t.at(430,take(CHAIN2,.05,.36,.85,120,8000,.05,.08),.7)
    t.at(660,take(2858,.15,.45,.7,100,9000,.002,.15),1.0); t.at(662,take(201,.0,.5,.8,60,6000,.002,.3),.9)
    t.at(735,take(SCRAPE,.35,.6,.8,150,6000,.05,.04),.65); t.at(735,take(CHAIN,.35,.55,1.2,150,8000,.02,.03),.6)
    t.at(930,take(2183,.02,.5,.75,60,10000,.001,.3),.9); t.at(930,boom(.7,1.0),1.0); t.at(930,take(CHAIN2,.42,1.5,.95,120,9500,.002,.7,.45),1.1)
    t.at(1230,take(CHAIN,.5,.95,.9,150,8000,.01,.2),.6)
def mirror(t):
    t.at(110,take(1326,.3,.6,1.2,120,7000,.02,.15),.4)
    t.by(395,take(882,.2,.66,1.4,300,9000,.12,.04),.6); t.at(150,moon(.5,.95,.15,.25),.4)
    t.at(388,take(1681,.0,.5,.8,120,9000,.002,.3),1.0); t.at(388,take(2825,.05,.35,1.0,300,9000,.004,.2),.35)
    t.at(512,glass_break(.95),1.25); t.at(512,boom(.7,1.1),.8); t.at(700,take(172,.2,.9,1.0,300,9000,.05,.3),.25)
def nibble(p=1.0): return take(1693,.0,.5,p,300,10000,.002,.25,.12)   # splinters of moon
def fire(d,a=.1,p=1.0): return take(1349,a,a+d*p,p,50,8000,.012,d*.6,d*.5)
def basic(t):
    t.at(190,take(1326,.0,.35,1.15,90,7000,.02,.2),.35); t.by(530,whoosh(.26,1.3),.6)
    t.at(500,blade(2,1.2),.9); t.at(517,fire(.45,.2,1.15),.6); t.at(517,boom(.35,1.3),.55)
def counter(t):
    t.by(620,back(moon(.32,1.1,.02,.25)),.6); t.by(745,whoosh(.22,1.3),.9)
    t.at(700,blade(0,.85),1.2); t.at(705,blade(1,.9),.7); t.at(733,boom(.6,1.0),.85); t.at(733,nibble(.9),.4)
def spark(t):
    t.at(120,moon(.62,1.0,.25,.15),.75); t.by(735,whoosh(.34,1.0),1.0)
    t.at(717,boom(.8,.95),1.2); t.at(717,glass_break(.8),.6); t.at(717,fire(.6,.2,.8),.5); t.at(735,moon(.9,.8,.02,.7),.5)
def aegis(t):
    t.at(265,tap(),.8); t.by(770,rise(take(1493,.9,2.0,2.0,120,8000,.1,.03),1.0),.7); t.at(300,moon(.5,.9,.2,.1),.4)
    t.at(762,take(1143,.42,1.1,.95,45,2500,.006,.4,.25),1.2); t.at(762,take(201,.0,.6,.6,60,3500,.003,.4,.2),.6); t.at(767,moon(1.0,.75,.02,.8),.7)
def moonmark(t):
    t.at(333,tap(),.6); t.at(120,moon(.4,1.1,.2,.15),.4); t.by(530,whoosh(.2,1.4),.6); t.by(596,whoosh(.18,1.6),.6)
    t.at(478,blade(1,1.2),.75); t.at(545,blade(0,1.1),.85)
    t.at(667,boom(.6,1.0),.8); t.at(667,take(2858,.15,.5,.6,80,8000,.002,.2),.9); t.at(667,moon(1.0,.78,.02,.8),.7)
def lash(t):
    for ms,i,p in ((503,1511,.8),(650,1511,.7)):
        t.by(ms+4,whoosh(.2,1.5),.8); t.at(ms,take(i,.0,.2,p,120,9000,.001,.12),1.0); t.at(ms,take(1508,.12,.6,.9,90,9000,.002,.3,.12),.7); t.at(ms,boom(.3,1.3),.55)
    t.at(655,fire(.5,.2,1.0),.35); t.at(880,blade(1,1.0),.8); t.at(975,blade(0,.85),1.1)
    t.at(1017,boom(.9,.9),1.2); t.at(1017,crash(.8,1.0),.45); t.at(1017,nibble(.8),.4)
def mend(t):
    t.at(258,tap(),.6); a=take(661,2.3,3.4,.9,120,3500,.3,.45); t.at(300,a,.8); t.at(300,take(1978,.2,1.0,.6,60,700,.3,.4),.25)
    t.at(560,take(490,.0,.3,.8,40,1500,.002,.1),.55); t.at(800,take(490,.0,.8,.8,40,1500,.002,.25),.9)
    t.at(800,take(878,.12,1.3,.85,150,6500,.03,.7),.8); t.at(830,take(876,1.6,2.7,.8,200,3500,.12,.8),.4)
def rift(t):
    t.at(333,tap(),.5); t.at(333,take(3208,.1,.75,.85,60,10000,.004,.4,.2),1.0); t.at(340,nibble(.7),.5); t.at(340,take(2630,1.8,2.7,1.0,80,4000,.1,.4),.35)
    for ms,k,p in ((567,1,1.1),(667,2,1.0),(817,0,.95),(917,0,.85)): t.at(ms-42,blade(k,p),.75 if ms<800 else 1.0)
    for ms in (817,917): t.at(ms,take(3208,.2,.55,1.1,90,10000,.002,.2,.1),.55)
    t.at(1100,glass_break(.75),1.1); t.at(1100,take(3208,.1,1.2,.7,40,9000,.002,.7,.3),.9); t.at(1100,boom(1.0,.8),1.1)
def renewal(t):
    t.at(258,tap(),.6); t.at(260,moon(.5,.8,.2,.2),.45); t.by(690,rise(take(1206,1.0,1.4,1.0,70,8000,.05,.02),1.2),.7); t.by(690,whoosh(.34,.8),1.0)
    t.at(667,take(1194,.0,1.3,.85,60,8000,.02,.8,.4),1.0); t.at(667,boom(.8,.9),1.1); t.at(667,blade(1,.8),.4)
    for i,ms in enumerate((817,930,1040,1150,1260)): t.at(ms,take(873,.05+.0*i,.5,.62+.05*i,300,7000,.05,.25),.28+.04*i)
    t.at(1250,take(878,.12,1.2,.95,150,6500,.03,.7),.7); t.at(900,moon(1.1,.85,.4,.5),.45)
def crucible(t):
    t.at(325,tap(),.5); t.at(330,moon(.7,.65,.2,.4),.5)
    for i,ms in enumerate((417,667,817)): t.at(ms+12,fire(.6,.12,1.1-.12*i),.38+.08*i); t.at(ms+12,boom(.35,1.2-.1*i),.25+.06*i)
    t.at(430,take(1331,.4,1.0,1.0,60,7000,.05,.05),.5); t.by(1290,back(take(1331,.45,.75,1.0,80,6000,.01,.25)),1.0); t.by(1290,take(1465,1.1,1.6,1.8,60,5000,.2,.01),.8)
    t.at(1317,take(1338,.12,1.5,.85,38,9000,.003,.8,.35),1.5); t.at(1317,boom(1.1,.75),1.0); t.at(1317,glass_break(.7),.6)
    t.at(1650,take(1143,.42,.9,1.1,45,2500,.01,.3,.2),.45); t.at(1640,moon(.9,.85,.06,.7),.6)
def execute(t):
    t.at(325,tap(),.5); t.at(200,moon(1.3,.62,.4,.4),.7)
    for i,ms in enumerate((567,717,850,983,1117)): t.at(ms-42,blade((1,2,0)[i%3],1.15-.05*i),.42+.05*i); t.at(ms,nibble(1.1-.06*i),.25)
    t.at(1333,take(2825,.03,.5,.6,120,8000,.01,.3),.6); t.at(1333,take(1331,.4,.8,.8,50,5000,.02,.2),.7); t.at(1333,take(661,3.2,3.6,1.0,150,5000,.05,.15),.7)
    t.by(1610,back(moon(.3,.9,.01,.25)),.8); t.by(1615,take(1465,1.1,1.6,2.0,60,5000,.15,.01),.8)
    t.at(1633,take(1338,.12,1.7,.8,36,9000,.003,.9,.4),1.7); t.at(1633,boom(1.3,.7),1.2); t.at(1633,glass_break(.65),1.0); t.at(1650,moon(1.7,.65,.05,1.3),.8)
    t.at(1850,crash(1.0,.9),.35); t.at(2230,take(878,.12,1.2,.85,150,6500,.05,.8),.5)
def shard(t):
    t.at(0,crash(.55,1.3),1.0); t.at(0,nibble(1.0),.4)
LEN=dict(judgement=2.7,sovereign=2.7,shackle=1.9,mirror=1.7,basic=1.1,counter=1.5,spark=1.8,aegis=1.9,moonmark=1.8,lash=2.1,mend=2.2,rift=2.3,renewal=2.5,crucible=2.7,execute=3.5,shard=.7)
def colour(x):
    n=len(x)+N(.05); f=np.maximum(np.fft.rfftfreq(n,1/SR),1); return np.fft.irfft(np.fft.rfft(x,n)*np.interp(np.log2(f),np.log2([30,60,110,300,2500,6000,12000]),[.2,.8,1.15,1.15,1.2,.9,.5]),n)[:len(x)]
def make(n):
    """[(delay in ms, sound)], in order: the pieces of the skill, all at one level"""
    t=Track(LEN[n],n); globals()[n](t); A=max(int(ms*SR/1000)+len(x) for _,ms,x in t.items); whole=np.zeros(A); segs={}
    for k,ms,x in t.items: i=int(ms*SR/1000); whole[i:i+len(x)]+=x; segs.setdefault(k,[]).append((i,x))
    w=colour(whole); e=np.sqrt(np.convolve(w**2,np.ones(N(.05))/N(.05),'same')).max(); out=[]
    for k in sorted(segs):
        a=min(i for i,_ in segs[k]); o=np.zeros(max(i+len(x) for i,x in segs[k])-a)
        for i,x in segs[k]: o[i-a:i-a+len(x)]+=x
        o=np.tanh(colour(o)*(.42/e)*1.75); o*=min(1,.89/np.abs(o).max()); loud=np.nonzero(np.abs(o)>.004)[0]; o=o[:loud[-1]+1]; m=min(len(o)//3,N(.12)); o[-m:]*=np.linspace(1,0,m)**2; o[:N(.002)]*=np.linspace(0,1,N(.002)); out.append((round(a*1000/SR),o))
    return out
VOL=dict(basic=-5.0,mend=-6.0,aegis=-4.0,counter=-3.0,moonmark=-3.0,spark=-2.0,lash=-1.0,shard=-7.0)
EARLY=15   # ms: a sound is heard about a frame after its delay ends
def wire(out,plan):
    import json,shutil
    p=ROOT/'data/audio.json'; a=json.loads(p.read_text(encoding='utf-8')); H=a['heroes']['hero_althea_cineris']['skills']; D='assets/audio/sfx/heroes/hero_althea_cineris/'
    for n,seg in plan.items():
        for f,ms in seg: shutil.copy(out/(f+'.wav'),ROOT/D); a['sounds'][f]={'file':'res://'+D+f+'.wav','volumeDb':VOL.get(n,0.0),'delayMs':0,'pitchVariance':0.02}
        if n=='shard': continue
        layers=[{'key':f,'delayMs':max(0,ms-EARLY)} for f,ms in seg]
        if n=='judgement': layers+=[{'key':'lu_shard','delayMs':ms-EARLY,'minStacks':k} for k,ms in ((1,1243),(2,1373),(3,1503))]   # one more stone for each Moonwick
        H['sk_althea_'+n]={'start':{'layers':layers},'impact':'none'}
    p.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    if len(sys.argv)<2: print(__doc__); sys.exit(2)
    out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True); plan={}
    for n in LEN:
        plan[n]=[]
        for k,(ms,x) in enumerate(make(n)): f=f'lu_{n}' if n=='shard' else f'lu_{n}_{k+1}'; s.write_wav(out/(f+'.wav'),x); plan[n].append([f,ms])
    print({n:[ms for _,ms in v] for n,v in plan.items()})
    if 'wire' in sys.argv[2:]: wire(out,plan)
