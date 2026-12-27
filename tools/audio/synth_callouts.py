# synth_callouts.py: each hero calls the name of the ultimate as it begins (Task 20.198). Kokoro-82M (Apache 2.0) reads it, then each voice gets a treatment of its own.
#   <python with kokoro-onnx, numpy, scipy; OMP_NUM_THREADS=3> -I tools/audio/synth_callouts.py <folder with kokoro-v1.0.onnx and voices-v1.0.bin> assets/audio/sfx/heroes [names]
#   (the model: see narrate.py). Valeria speaks with the two screams of her change (art_src/hero_valeria/sound/, CC0; gst-launch-1.0 decodes them).
#   The owner's choices, 2026-12-27: the Samurai a woman's voice in Japanese (Enma-zan) with a demon under it; Aldric shouts, his legion answers "Verdict!";
#   Althea with breath in her voice; Valeria like the scream of her change: words in front in her own form, the scream itself speaking in the Corrupted one.
import sys,os,wave,subprocess,tempfile,numpy as np
from scipy import signal
from kokoro_onnx import Kokoro
SR=24000; K=Kokoro(sys.argv[1]+'/kokoro-v1.0.onnx',sys.argv[1]+'/voices-v1.0.bin')
def style(v): return sum(K.get_voice_style(p.split('*')[0])*float(p.split('*')[1] if '*' in p else 1) for p in v.split('+')).astype(np.float32)
def read(text,voice,secs,deep,lang='en-us',ph=False):   # deep: how much lower; secs: how long the words last in the end
    go=lambda sp: K.create(text,voice=style(voice),speed=sp,lang=lang,trim=True,is_phonemes=ph)[0].astype(float)
    a=go(1.0); sp=float(np.clip(a.size/SR/deep/secs,0.6,1.9)); a=go(sp)
    return signal.resample_poly(a,1000,round(1000*deep))
def f(x,kind,hz,o=2): return signal.sosfilt(signal.butter(o,np.array(hz)/(SR/2),kind,output='sos'),x)
def low(x,r): # the same words r lower, as long as before (overlap-add stretch)
    y=signal.resample_poly(x,1000,round(1000*r)); n=960; h=240; w=np.hanning(n); out=np.zeros(x.size+2*n); nm=out.copy(); st=y.size/x.size; prev=0
    for i in range(0,x.size-n,h):
        c=int(i*st); best=c
        if i:
            tgt=out[i:i+n-h]/np.maximum(nm[i:i+n-h],1e-3); s=[(float(np.dot(tgt,y[q:q+n-h])),q) for q in range(max(0,c-200),min(y.size-n,c+200),4)]
            if s: best=max(s)[1]
        g=y[best:best+n]
        if g.size<n: break
        out[i:i+n]+=g*w; nm[i:i+n]+=w
    return (out/np.maximum(nm,1e-2))[:x.size]
def even(x,th=0.07,p=0.5):
    x=x/np.sqrt((x**2).mean())*0.13; e=np.sqrt(signal.sosfiltfilt(signal.butter(1,16/(SR/2),'low',output='sos'),x**2).clip(1e-9)); return x*np.where(e>th,(th/e)**p,1.0)
def room(x,secs,dec,band,wet,pre=0.02,seed=3):
    r=np.random.default_rng(seed); t=np.arange(int(SR*secs))/SR; h=r.standard_normal(t.size)*np.exp(-t*dec); h[:int(SR*pre)]=0; h=f(h,'band',band); h/=np.sqrt((h**2).sum())
    a=np.concatenate([x,np.zeros(int(SR*secs*0.8))]); return a+wet*signal.fftconvolve(a,h)[:a.size]
def grit(x,k): return np.tanh(x*k)/np.tanh(k*0.35)*0.35
def shift(x,s): return np.concatenate([np.zeros(int(SR*s)),x])[:x.size]
def moon(x):      # Althea: close and clear, then a long silver room
    x=even(f(x,'high',120)); y=x+0.35*f(x,'band',[3000,7000]); return room(y,2.0,2.8,[500,6500],0.24,0.045)
SND=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/art_src/hero_valeria/sound'
def rec(i):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['gst-launch-1.0','-q','filesrc',f'location={SND}/{i}.mp3','!','decodebin','!','audioconvert','!','audioresample','!',f'audio/x-raw,format=S16LE,channels=1,rate={SR}','!','filesink',f'location={d}/x'],check=True)
        return np.fromfile(d+'/x','<i2')/32768
def effort(x,amt):  # a voice raised: its pitch climbs where it is loud, and the throat opens (more edge, less chest)
    e=np.sqrt(signal.sosfiltfilt(signal.butter(1,7/(SR/2),'low',output='sos'),x**2).clip(1e-9)); e/=e.max(); r=1+amt*(e-0.35); y=np.interp(np.arange(0,1,1/x.size)*np.cumsum(r)[-1],np.cumsum(r),x)
    pos=np.cumsum(r); pos=pos[pos<x.size-1]; return np.interp(pos,np.arange(x.size),x)
def open_throat(x): return x+0.9*f(x,'band',[1300,3800])+0.4*f(x,'band',[3800,8000])-0.35*f(x,'low',260)
def cross(words,car,q=26,keep=1.0): # the carrier (a scream) says the words: its own spectrum flattened, theirs laid on it
    n=1024; h=256; car=np.resize(car,words.size); _,_,A=signal.stft(words,SR,nperseg=n,noverlap=n-h); _,_,B=signal.stft(car,SR,nperseg=n,noverlap=n-h); k=np.hanning(q); k/=k.sum()
    env=lambda M: np.apply_along_axis(lambda c: np.convolve(c,k,'same'),0,abs(M))
    E=env(A); g=E/(env(B)+0.02*env(B).max()); _,y=signal.istft(B*g**keep,SR,nperseg=n,noverlap=n-h); y=y[:words.size]; return y/np.sqrt((y**2).mean())*np.sqrt((words**2).mean())
def climb(x,a,b,secs): pos=np.cumsum(np.linspace(a,b,int(SR*secs))); return np.interp(pos,np.arange(x.size),x,right=0)
def howl(mix):
    def go(x):
        x=even(f(effort(x,0.16),'high',100),0.06,0.6); d=x.size/SR+.05; dm=rec(333832)[int(.95*SR):]; hr=rec(673427)[int(.05*SR):int(.98*SR)]
        t1=cross(x,climb(dm,.86,1.25,d)[:x.size]); t2=cross(x,climb(np.concatenate([hr,hr[::-1]]),1.0,1.12,d)[:x.size]); t3=cross(low(x,.55),climb(dm,.5,.62,d)[:x.size],40)
        y=(1-mix)*open_throat(grit(x*1.3,2.4))*1.1+mix*(1.0*t1+0.7*t2)+0.45*mix*t3+.25*low(x,.6)
        return room(grit(y,1.7),0.3,14,[180,4500],0.1)
    return go
def hero(crowd,late,big):   # Aldric: he shouts it to the whole field, and his legion shouts it back
    def go(x):
        x=even(f(effort(x,0.2),'high',75),0.08,0.55); y=grit(open_throat(x)*1.3,2.2)+0.25*f(x,'low',180); L=y.size+int(SR*(late+.25)); z=np.concatenate([y,np.zeros(L-y.size)])*1.0; c=np.zeros(L)
        for v in CROWD:
            w=v; i=int(SR*(late+r0.uniform(0,.07))); m=min(w.size,L-i); c[i:i+m]+=w[:m]*r0.uniform(.7,1)
        c=f(c,'band',[140,4200]); c=c/np.sqrt((c**2).mean())*np.sqrt((y**2).mean())*crowd; return room(z+c,1.8,3.0,[180,4200],big,0.03)
    return go
r0=np.random.default_rng(4); CROWD=[]
def muster(word,secs):
    for v,d in(('am_onyx',.88),('bm_george',.95),('am_michael',1.0),('bm_lewis',.92),('am_eric',1.05),('bm_daniel',.98),('am_adam',.86),('am_fenrir',1.02)):
        x=open_throat(even(effort(read(word,v,secs,d,'en-us'),.2),.08,.55)); CROWD.append(x); CROWD.append(signal.resample_poly(x,1000,1055))
def onna(sub,g):   # the Samurai as a woman of the sword: a sharp voice from the belly, embers in the throat
    def go(x):
        x=even(f(effort(x,.15),'high',110),.07,.55); y=open_throat(grit(x*1.3,g))+sub*grit(f(low(x,.6),'low',1500),3)+.25*f(x,'low',320); return room(y,.9,6,[250,4200],.17)
    return go
#            folder                   treatment           voice                    seconds deep  lang    text                          loudness
T={'callout_samurai':('hero_hellfire_samurai',onna(.35,2.8),'jf_nezumi*0.5+jf_alpha*0.5',1.1,.88,'ja','eɴma! zaɴ!',1.35),
 'callout_aldric':('hero_aldric_veyr',hero(.8,.62,.28),'am_michael*0.5+am_onyx*0.5',1.2,1.0,'en-gb','Bastion Verdict!',1.5),
 'callout_althea':('hero_althea_cineris',moon,'af_nicole*0.5+bf_isabella*0.5',1.6,1.0,'en-gb','Sanctum of the Waning Moon.',1.5),
 'callout_valeria':('hero_valeria_veyr',howl(.4),'af_kore',1.15,.96,'en-us','The Last Heartbeat!',1.45),
 'callout_valeria_dark':('hero_valeria_veyr',howl(.72),'af_kore',1.2,.98,'en-us','The Last Heartbeat!',1.45)}
def f0(a):
    v=[]
    for i in range(0,a.size-1200,600):
        x=a[i:i+1200]
        if np.sqrt((x**2).mean())<0.02: continue
        c=np.correlate(x,x,'full')[1199:]; k=np.argmax(c[SR//380:SR//55])+SR//380
        if c[k]>0.45*c[0]: v.append(SR/k)
    return np.median(v) if v else 0
for n in (sys.argv[3].split(',') if len(sys.argv)>3 else T):
    folder,tr,v,secs,deep,lang,txt,loud=T[n]
    if n=='callout_aldric': muster('Verdict!',.65)
    a=read(txt,v,secs,deep,lang,lang=='ja'); y=tr(a); m=int(SR*0.3); y[-m:]*=np.linspace(1,0,m)
    y*=0.16/np.sqrt((y[:a.size]**2).mean()); y=np.tanh(y*1.1)/1.1; y*=min(1,0.93/abs(y).max()); y=np.tanh(y*loud*1.05)/1.05
    p=f'{sys.argv[2]}/{folder}'; os.makedirs(p,exist_ok=True)
    w=wave.open(f'{p}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
    print(n,'words %.2f file %.2f f0 %.0f peak %.2f rms %.3f'%(a.size/SR,y.size/SR,f0(a),abs(y).max(),np.sqrt((y[:a.size]**2).mean())))
