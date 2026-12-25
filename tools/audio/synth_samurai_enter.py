#!/usr/bin/env python3
"""The two sounds made for the Samurai's entrance (fx/ink/enter.py), mixed from the pyre_* sounds of synth_samurai.py that lie in the same folder:
enter_draw (the pit's last fire is drawn into the scabbard: it ends 0.72 s in, when the guard meets the mouth) and enter_land (he lands: deep, dry, the floor breaks).

  <venv python> -I tools/audio/synth_samurai_enter.py assets/audio/sfx/heroes/hero_hellfire_samurai     (needs numpy and scipy)"""
import sys,wave,numpy as np
from scipy.signal import butter,sosfilt
D=sys.argv[1]

# enter_draw
def rd(n):
    w=wave.open(f'{D}/{n}.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
    return (a.reshape(-1,w.getnchannels()).mean(1),w.getframerate())
a,r=rd('pyre_burst4'); b,_=rd('pyre_burst2')
n=int(r*.72); out=np.zeros(n); x=a[::-1]; out[-len(x):]+=x[-n:]; y=b[::-1]*0.7; out[-len(y)-int(.10*r):-int(.10*r)]+=y
t=np.arange(n)/n; lo=sosfilt(butter(2,900,'low',fs=r,output='sos'),out); out=lo*(1-t**1.5)+out*t**1.5      # it brightens as it comes near
out*=np.clip(t/0.25,0,1)**1.3; out[-int(.012*r):]*=np.linspace(1,0,int(.012*r))**1.5
out*=0.62/np.abs(out).max()
w=wave.open(f'{D}/enter_draw.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(r); w.writeframes((out*32767).astype('<i2').tobytes()); w.close()

# enter_land: the fourth burst much deeper, its low end up, the planted sword and the cracks for the stone
def rd(n):
    w=wave.open(f'{D}/{n}.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
    return a.reshape(-1,w.getnchannels()).mean(1),w.getframerate()
slow=lambda a,k: np.interp(np.arange(0,len(a)-1,k),np.arange(len(a)),a)
a,r=rd('pyre_burst4'); p,_=rd('pyre_plant'); c,_=rd('pyre_crack')
n=int(r*.85); o=np.zeros(n)
def put(x,at,g):
    i=int(at*r); x=x[:n-i]; o[i:i+len(x)]+=x*g
d=slow(a,.62); put(d+1.6*sosfilt(butter(2,150,'low',fs=r,output='sos'),d),0,.9); put(slow(p,.8),.025,.9); put(slow(c,.85),.03,.55); put(slow(c,.7),.11,.3)
t=np.arange(n)/r; o*=np.where(t<.16,1,np.exp(-(t-.16)/.15)); o[-int(.03*r):]*=np.linspace(1,0,int(.03*r)); o=np.tanh(o/np.abs(o).max()*1.9); o*=.86/np.abs(o).max()
w=wave.open(f'{D}/enter_land.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(r); w.writeframes((o*32767).astype('<i2').tobytes()); w.close()
