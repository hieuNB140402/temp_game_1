"""usage: python3 tools/sim/ch45_ramp.py tools/sim/ch45_solution.json   writes the fitted, smoothed scales of chapters 4 and 5 into data/stages.json (combat_sim.gd refine with SOLVEATK=1 wrote the json files: atkScale is taken as solved, hpScale smoothed)."""
import json,re,sys,math
N={4:[34.5,37.5,40.0,42.5,44.5],5:[44.0,48.0,52.5,57.5,62.5]}
E={4:[18.8,20.0,21.2,22.6,24.0],5:[26.0,29.0,31.5,34.5,38.0]}
F={4:[25.0,26.5,28.0,30.0,61.0],5:[35.0,38.0,41.5,45.5,165.0]}
STAND_IN={}   # 5-5's boss, Syzareth, has numbers of his own (spec 11 section 7b): skipped below
atk={}
for f in sys.argv[1:]:
    for k,v in json.load(open(f)).items():
        if ':' in k: atk[k]={int(i):n['atkScale'] for i,n in v.items()}
s=open('data/stages.json').read()
for ch in (4,5):
    for i in range(5):
        a=s.index('"chapter": %d,\n      "stage": %d,'%(ch,i+1)); b=s.find('"chapter": ',a+20); b=len(s) if b<0 else b
        t=s[a:b]; parts=re.split(r'(?="type": "BATTLE")',t); n=len(parts)-1
        for j in range(1,n+1):
            if '"enemy_syzareth"' in parts[j] or '"enemy_azkarn"' in parts[j]: continue   # set by hand from fights
            role=re.search(r'"role": "(\w+)"',parts[j])[1]; hp=N[ch][i] if role=='NORMAL' else (F[ch][i] if j==n else E[ch][i]); at=round(atk['%d:%d'%(ch,i+1)][j-1]*(STAND_IN.get('%d:%d'%(ch,i+1),1) if j==n else 1),2)
            for key,val in (('statScale',round(math.sqrt(hp*at),2)),('hpScale',hp),('atkScale',at)): parts[j]=re.sub(r'"%s": [\d.]+'%key,'"%s": %s'%(key,val),parts[j],count=1)
        s=s[:a]+''.join(parts)+s[b:]
json.loads(s); open('data/stages.json','w').write(s)
