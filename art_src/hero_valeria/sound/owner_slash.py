"""The owner's sword sound (slpash_2.m4a, decoded to a wav) -> vv_slash.wav and vv_slash_hit.wav, the sound of every cut of Valeria.
gst-launch-1.0 filesrc location=slpash_2.m4a ! decodebin ! audioconvert ! audioresample ! audio/x-raw,format=S16LE,rate=44100,channels=2 ! wavenc ! filesink location=slash.wav
<venv python> -I owner_slash.py slash.wav <out dir>, then tools/audio/synth_valeria.py <out dir> and wire_cues.py wire <out dir> --manifest tools/audio/valeria_cues.json
vv_slash.wav: its level raised and its end made to die away (the file stops while it still rings: the last 0.15 s fade into a tail of its own sound); vv_slash_hit.wav: the same without its first 70 ms."""
import sys,os,wave,numpy as np
OUT=sys.argv[2]; w=wave.open(sys.argv[1]); r=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2)/32768; x=x*(10**(-1.0/20)/abs(x).max())
def smooth(x, tail=0.6, tau=0.13):
    n=len(x)+int(tail*r); g=np.random.default_rng(7); t=np.arange(int((tail+0.1)*r))/r
    out=np.zeros((n,2)); fade=np.ones(len(x)); k=int(.15*r); fade[-k:]=0.5+0.5*np.cos(np.linspace(0,np.pi,k)); out[:len(x)]=x*fade[:,None]
    for c in (0,1):
        ir=g.standard_normal(len(t))*np.exp(-t/tau); ir[:int(.012*r)]=0; m=len(x)+len(ir); w=np.fft.irfft(np.fft.rfft(x[:,c],m)*np.fft.rfft(ir,m),m)
        F=np.fft.rfft(w); q=np.fft.rfftfreq(m,1/r); F*=np.clip((q-180)/220,0,1)/(1+(q/6500)**2); w=np.fft.irfft(F,m)[:n]
        a=int((len(x)/r-.05)*r); e=np.sqrt((x[a-k//2:a,c]**2).mean()); w*=e/np.sqrt((w[a-k//2:a]**2).mean())   # as loud as the slash where it takes over
        rise=np.clip((np.arange(n)/r-(len(x)/r-.2))/.15,0,1); out[:,c]+=w*(0.12+0.88*rise)*np.clip((n-np.arange(n))/(.12*r),0,1)
    return out*min(1.0,0.89/abs(out).max())
x=smooth(x)
os.makedirs(OUT,exist_ok=True)
def put(n,y):
    o=wave.open(OUT+'/%s.wav'%n,'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(r); o.writeframes((y*32767).astype(np.int16).tobytes()); o.close()
put('vv_slash',x); k=int(.07*r); y=x[k:].copy(); f=int(.004*r); y[:f]*=np.linspace(0,1,f)[:,None]; put('vv_slash_hit',y)
