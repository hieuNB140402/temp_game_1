#!/usr/bin/env python3
"""How fast skill levels go for a price curve (Task 20.212, docs/ai_specs/12_economy.md): the day six skills of Aldric are at level 2, 3, 5, one hero, all four; what Gold is spent on.
  python3 tools/sim/skill_pace.py <minutes a day> <ads a day> <sim|focus> <runs> <Gold per AP for level 2,3,4,5> [days]
"sim" is the player of economy_sim.py (gear first, a level when it is cheap next to his purse); "focus" puts every Gold into his six skills first: the fastest anybody can be.
Both save once the best gear is done. All four heroes are bought."""
import json, os, random, statistics as st, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, R + '/tools/sim')
import economy_sim as E  # noqa: E402
mins,ads,pol,runs=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); cur=[int(x) for x in sys.argv[5].split(',')]; days=int(sys.argv[6]) if len(sys.argv)>6 else 150
S=dict(E.DEFAULT_S); S.update(minutes=mins,ads=ads); S.update({k:v for k,v in json.load(open(R+'/tools/sim/economy_final.json')).items() if k!='_doc'})
for k,m in (('mode_mult','goldMult'),('mode_stone_mult','stonesMult'),('mode_gems_mult','gemsMult')): S[k]=E.ECON['modeRewards'][m]
S['heroes_wanted']=['hero_hellfire_samurai','hero_althea_cineris','hero_valeria_veyr']; S['skill_heroes']=4; S['skill_gold']=cur; E.TREES['levels']['max']=len(cur)+1
ALD='hero_aldric_veyr'; TOP=len(cur)+1
class P(E.Player):
    def six(s):
        ns=[n for n in s.tree[ALD]['nodes'] if (ALD,n['id']) in s.nodes_bought]
        for n in ns: s.eq.append(n['skillId']) if n['skillId'] not in s.eq and len(s.eq)<6 else None
        return s.eq
    def focus(s):
        while True:   # the six he fights with, the cheapest level first, before gear and chests
            c=[((cur[s.skill_lv.get(k,1)-1])*max(1,E.SKILLS[k]['apCost']),k) for k in s.six() if s.skill_lv.get(k,1)<TOP]
            if not c or s.w['gold']<min(c)[0]: return
            g,k=min(c); s.pay('gold',g,'skill_levels'); s.skill_lv[k]=s.skill_lv.get(k,1)+1
    def after_run(s,final=False):
        s.tree_buy()
        if pol=='focus': s.focus()
        super().after_run(final)
out={}; add=lambda k,v: out.setdefault(k,[]).append(v)
for i in range(runs):
    p=P(S,random.Random(1000+i)); p.eq=[]; got={}; inc=[]; lv=[]; sink=[]
    for d in range(1,days+1):
        p.play_day(); p.check_done(); six=p.six(); L=p.skill_lv
        def mark(k,c):
            if c and k not in got: got[k]=d
        for n in range(2,TOP+1):
            if n in (2,3,5,TOP): mark('six%d'%n, len(six)==6 and all(L.get(k,1)>=n for k in six))
        mark('one', all(L.get(n['skillId'],1)>=TOP for n in p.tree[ALD]['nodes']))
        mark('all', len(p.heroes)==4 and p.skills_done())
        for k in ('hero','gear','relics','trees','campaign','everything'): mark(k, k in p.done_day)
        inc.append(sum(v.get('gold',0) for v in p.inc.values())); lv.append(sum(v-1 for v in L.values())); sink.append({k:v.get('gold',0) for k,v in p.sink.items()})
        if d>=30 and 'all' in got and 'everything' in got: break
    for k in ('six2','six3','six5','one','all','campaign','hero','gear','relics','everything'): add(k,got.get(k,days+1))
    w=lambda a,x,y:(a[min(y,len(a))-1]-(a[x-1] if x else 0))/(y-x)
    for n,(x,y) in dict(w1=(0,7),w2=(7,14),w4=(21,28)).items(): add('lv_'+n,w(lv,x,y)); add('gold_'+n,w(inc,x,y))
    for k in ('skill_levels','skill_tree','gear_upgrade','chest_gold','relic_upgrade'): add('s30_'+k,100*sink[29].get(k,0)/max(1,sum(sink[29].values())))
print(json.dumps(dict(m=mins,ads=ads,pol=pol,cur=cur,**{k:round(st.median(v),1) for k,v in out.items()})))
