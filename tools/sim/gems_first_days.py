"""Gems earned in the first N days by source (median of runs): python3 tools/sim/gems_first_days.py <minutes> <ads> [days] [key=value...]"""
import sys,os,json
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')); sys.path.insert(0,'tools/sim')
import economy_sim as E
mi,ad=int(sys.argv[1]),int(sys.argv[2]); N=int(sys.argv[3]) if len(sys.argv)>3 else 5
S=dict(E.DEFAULT_S); S['minutes']=mi; S['ads']=ad; sc=json.load(open('tools/sim/economy_final.json')); S.update(sc)
for k,m in (('mode_mult','goldMult'),('mode_stone_mult','stonesMult'),('mode_gems_mult','gemsMult')):
    if k not in sc: S[k]=E.ECON['modeRewards'][m]
for k in ('econ','heroes','boxes'):
    v=S.pop(k,{}); assert not v,(k,v)
S['heroes_wanted']=["hero_hellfire_samurai","hero_althea_cineris","hero_valeria_veyr"]
for a in sys.argv[4:]: k,v=a.split('='); S[k]=json.loads(v)
R=[];src={}
for i in range(30):
    p,_=E.simulate(S,1000+i,N); g={s:d.get('gems',0) for s,d in p.inc.items() if d.get('gems')}
    R.append(sum(g.values())); 
    for s,v in g.items(): src[s]=src.get(s,0)+v/30
    st=p.stage
R.sort(); print('min %d ads %d day %d: %d (%d-%d) + start %d  stage#%d '%(mi,ad,N,R[15],R[3],R[27],E.ECON['startWallet']['gems'],st), {k:round(v) for k,v in sorted(src.items(),key=lambda x:-x[1])})
