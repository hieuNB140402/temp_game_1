#!/usr/bin/env python3
"""ac_parry: Althea's parry (Task 20.177), steel on the moon. A hard bright strike (the CC0 sword recordings of art_src/parry_sounds), a ring of overtones in silver, each a pair a few Hz
apart so that it shimmers, and a stone nave that answers. The owner's words: "có tiếng vang, nghệ thuật" as in Sekiro; the sound is our own, nothing is taken from that game.
  <venv python> -I tools/audio/synth_althea_parry.py <out>     (needs numpy and GStreamer; the file goes to assets/audio/sfx/heroes/hero_althea_cineris/). Deterministic."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import numpy as np, synth_parry as P
from pathlib import Path
SR=P.SR; T=11   # ms: the tap answers at once, as in the first version
def N(t): return int(t*SR)
def cut(i,a,b,p=1.0,lo=0,hi=0,tail=.1):
    x=P.recording(i)[N(a):N(b)]; x=np.interp(np.arange(0,len(x)-1,p),np.arange(len(x)),x); n=len(x)+N(.05); f=np.maximum(np.fft.rfftfreq(n,1/SR),1); g=np.ones(len(f))
    if lo: g=g/(1+(lo/f)**4)
    if hi: g=g/(1+(f/hi)**4)
    x=np.fft.irfft(np.fft.rfft(x,n)*g,n)[:len(x)]; m=min(len(x),N(tail)); x[-m:]*=.5+.5*np.cos(np.linspace(0,np.pi,m)); x[:N(.0004)]*=np.linspace(0,1,N(.0004)); return x/np.abs(x).max()
def onset(i,thr=.35):
    x=np.abs(P.recording(i)); return max(0,int(np.nonzero(x>x.max()*thr)[0][0])/SR-.0015)
def ring(parts,L,seed,bend=0.0):
    """overtones (Hz, level, seconds to die): each a pair a few Hz apart, so that it shimmers; `bend`: struck a hair sharp, it settles"""
    t=np.arange(N(L))/SR; o=np.zeros(len(t)); rg=np.random.default_rng(seed)
    for f,g,tau in parts:
        for d,k in ((-.5,1.0),(.5,.75)):
            w=rg.uniform(2.5,6.5); o+=k*g*np.exp(-t/tau)*np.sin(2*np.pi*((f+d*w)*(t+bend*.02*(1-np.exp(-t/.02))))+rg.uniform(0,6.28))
    o[:N(.0008)]*=np.linspace(0,1,N(.0008)); return o/np.abs(o).max()
def nave(x,L,seed,lo=500,hi=6000,pre=.022):
    """a stone nave: a few clear early answers, then a long soft wash"""
    rg=np.random.default_rng(seed); n=N(L); h=rg.standard_normal(n)*np.exp(-np.arange(n)/SR/(L/4.5)); h[:N(pre)]=0; f=np.maximum(np.fft.rfftfreq(n,1/SR),1); h=np.fft.irfft(np.fft.rfft(h)/(1+(lo/f)**4)/(1+(f/hi)**2),n); h/=np.sqrt((h**2).sum())
    for ms,g in ((31,.5),(47,.42),(73,.34),(109,.26)): h[N(ms/1000)]+=g
    m=len(x)+n; return np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(h,m),m)
def put(o,ms,x,g): i=N(ms/1000); x=x[:len(o)-i]; o[i:i+len(x)]+=x*g
CL,TP=881403,844258; a,b=onset(CL),onset(TP)
body=lambda p,g:cut(P.BLOCK,onset(P.BLOCK),onset(P.BLOCK)+.16,p,140,1400,.1)*g     # the weight behind the edge
def moonbell():   # lower and nobler: an open fifth in silver, slow to die
    d=np.zeros(N(1.3)); put(d,T,cut(TP,b,b+.12,.95,900,8500,.08),.7); put(d,T,cut(CL,a,a+.7,.88,250,8500,.3),.9); put(d,T,body(1.0,.7),1)
    put(d,T,ring([(1318,.8,.42),(1976,1,.38),(2790,.5,.26),(3951,.42,.2),(5290,.2,.12)],1.25,2,.015),.42); return d,.42,1.4
def finish(d,wet,L):
    w=nave(d,L,7); o=np.zeros(max(len(d),len(w))); o[:len(d)]+=d; o[:len(w)]+=w*wet
    e=lambda x:np.sqrt(np.convolve(x**2,np.ones(N(.05))/N(.05),'same')).max(); o=np.tanh(o*(.3/e(o))*1.5); o*=.36/e(o); o*=min(1,.93/np.abs(o).max()); k=np.nonzero(np.abs(o)>.003)[0][-1]; o=o[:k+1]; m=N(.25); o[-m:]*=np.linspace(1,0,m)**2; return o
if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    P.write_wav(Path(sys.argv[1])/'ac_parry.wav', finish(*moonbell()))
