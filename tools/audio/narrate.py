# narrate.py: the narrator of the cutscenes. Kokoro-82M (Apache 2.0) reads a line, then it is lowered and given weight and a stone room.
#   <python 3.14 with kokoro-onnx, onnxruntime, numpy, scipy> -I tools/audio/narrate.py <folder with kokoro-v1.0.onnx and voices-v1.0.bin> assets/audio/voice data/cutscenes.json
#   The model: github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0. The voice (am_michael with am_onyx) is the owner's choice, 2026-12-26.
#   voice: a name, or "a*0.6+b*0.4"; deep: how much lower (1 = as it is), pace: speed of reading
import sys,numpy as np
from scipy import signal
from kokoro_onnx import Kokoro
SR=24000
class Narrator:
    def __init__(s,d): s.k=Kokoro(d+'/kokoro-v1.0.onnx',d+'/voices-v1.0.bin')
    def style(s,v): return sum(s.k.get_voice_style(p.split('*')[0])*float(p.split('*')[1] if '*' in p else 1) for p in v.split('+'))
    def read(s,text,voice,pace=0.86,deep=0.91,lang='en-gb'):
        a,sr=s.k.create(text,voice=s.style(voice).astype(np.float32),speed=pace/deep,lang=lang,trim=True); assert sr==SR
        a=signal.resample_poly(a.astype(float),1000,round(1000*deep))      # lower, and slower by as much (the reading is quicker for it)
        return a
def room(n,secs=1.5,seed=3):
    r=np.random.default_rng(seed); t=np.arange(int(SR*secs))/SR
    h=r.standard_normal(t.size)*np.exp(-t*4.6); h[:int(SR*0.018)]=0
    b,a=signal.butter(2,[180/(SR/2),2600/(SR/2)],'band'); h=signal.lfilter(b,a,h); return h/np.sqrt((h**2).sum())
def treat(a,wet=0.17):
    a=signal.sosfilt(signal.butter(2,62/(SR/2),'high',output='sos'),a)
    lo=signal.sosfilt(signal.butter(2,190/(SR/2),'low',output='sos'),a); a=a+0.45*lo
    pres=signal.sosfilt(signal.butter(2,[2400/(SR/2),5200/(SR/2)],'band',output='sos'),a); a=a+0.22*pres
    env=np.sqrt(signal.sosfiltfilt(signal.butter(1,14/(SR/2),'low',output='sos'),a**2).clip(1e-9)); th=0.09
    a=a*np.where(env>th,(th/env)**0.4,1.0)                                  # an even, close voice
    a=np.concatenate([a,np.zeros(int(SR*1.1))]); w=signal.fftconvolve(a,room(0))[:a.size]
    out=a+wet*w; out[-int(SR*0.4):]*=np.linspace(1,0,int(SR*0.4))
    return out*0.89/np.abs(out).max()
def f0(a):
    v=[]
    for i in range(0,a.size-1200,600):
        x=a[i:i+1200]; 
        if np.sqrt((x**2).mean())<0.04: continue
        c=np.correlate(x,x,'full')[1199:]; k=np.argmax(c[SR//260:SR//55])+SR//260
        if c[k]>0.45*c[0]: v.append(SR/k)
    return np.median(v) if v else 0
def save(p,a):
    import wave; w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype('<i2').tobytes()); w.close()

import json,os
n=Narrator(sys.argv[1]); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
d=json.load(open(sys.argv[3]))['scenes']; say={'The Order fed its altar one life after another.':'The Order fed its altar, one life after another.','At the last one, the sky cracked and the sun went out.':'At the last one, the sky cracked, and the sun went out.','Inside, the scratches begin at the shoulder and end at the ground.':'Inside, the scratches begin at the shoulder, and end at the ground.'}
for s in d:
    for i,b in enumerate(d[s]['beats']):
        if not b.get('say'): continue
        a=n.read(say.get(b['say'],b['say']),'am_michael*0.6+am_onyx*0.4',deep=0.88,lang='en-us'); o=treat(a); o*=0.11/np.sqrt((o[:a.size]**2).mean()); o=np.tanh(o*1.05)/1.05
        save(f'{out}/vo_{s}_{i+1}.wav',o); print(s,i+1,'spoken %.2f file %.2f f0 %.0f peak %.2f'%(a.size/SR,o.size/SR,f0(a),abs(o).max()),b['say'])
