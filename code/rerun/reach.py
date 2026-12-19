# Final score. Run from the run folder (owners) or the sales-and-marketing run folder:
#   python3 ../../../code/rerun/reach.py owners|sales
# Reached = a company where the tool named a right person and gave, itself, an email for that person that BounceBan calls deliverable or risky.
# Main number: the first 3 people in the order the tool's API gave them. Second number: 3 picked from everything it returned, by our title list.
# Writes csv files with no people's names or emails.
import json,os,sys,glob,csv,collections; sys.path[:0]=['.','check']
from fractions import Fraction
from score import R,C,P,pid
which=sys.argv[1]; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','data','rerun')
from names import NAME
NOEMAIL={'crustdata':'its email lookup costs about $0.60 a person; left out for cost','oceanio':'its email lookup needs an Ocean.io account of our own, which we did not have; the reseller we used for its search does not cover it'}
SKIP={'openmart'} if which=='sales' and not os.path.exists('out/openmart.jsonl') else set()      # through Clay, Openmart's search takes no job titles; on its own API (out/openmart.jsonl) it does
OWN={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob('own/*.json')}; BB=json.load(open('check/bb.json')); OKS=('right','not believable')
ok=lambda e:bool(e) and BB.get(e,{}).get('r') in('deliverable','risky')
PPL=collections.defaultdict(lambda:collections.defaultdict(int))
for r in json.load(open('people.json')): PPL[r['tool']][r['domain']]+=1
OM={json.loads(l)['k'] for l in open('out/openmart.jsonl')} if os.path.exists('out/openmart.jsonl') else None   # the companies Openmart's own API was asked about
def comps(t): return [d for d,c in C.items() if not(t=='apollo' and c['source']=='Apollo') and not(t=='openmart' and OM is not None and d not in OM)]
def stat(t,q,drop=()):   # drop: people whose email is left out, to see what a set of lookups added
    D=set(comps(t)); O={i:e for i,e in OWN.get(t,{}).items() if i not in drop}; L=[(d,i,s) for d,X in R[q].items() if d in D for i,s in X]
    named={d for d in PPL[q] if d in D}; right={d for d,i,s in L if s=='right'}; reach={d for d,i,s in L if s in OKS and ok(O.get(i))}
    em=[O[i] for d,i,s in L if s in OKS and O.get(i) and O[i] in BB]; bounce=round(100*sum(BB[e]['r']=='undeliverable' for e in em)/len(em),1) if em else ''
    judged=[s for d,i,s in L if s not in('unconfirmed','hidden name')]
    could={d for d,i,s in L if s in OKS}   # every company that would count if each of the tool's people had a working email: the most the tool could score
    return dict(D=D,named=named,right=right,reach=reach,could=could,bounce=bounce,people=len(L),pright=round(100*sum(s in OKS for s in judged)/len(judged)) if judged else '')
tools=[t for t in NAME if t in R and t not in SKIP]; S={t:(stat(t,t),stat(t,t+'~rank')) for t in tools}; pc=lambda a,b:int(Fraction(1000*a,b)+Fraction(1,2))/10 if b else ''   # one decimal, halves up: 185 of 400 is 46.3, where round() gives 46.2
def W(name,head,rows):
    with open(os.path.join(OUT,name),'w',newline='') as f: w=csv.writer(f); w.writerow(head); w.writerows(rows)
scored=sorted([t for t in tools if t not in NOEMAIL],key=lambda t:-len(S[t][0]['reach'])/len(S[t][0]['D']))
W(which+'-ranking.csv',['tool','companies searched','anyone named','right person named','reached with its own working email','percent reached','reached, ranked pick','percent reached, ranked pick','people returned (first 3)','percent of names right','percent of its emails that bounce'],
  [[NAME[t],len(a['D']),len(a['named']),len(a['right']),len(a['reach']),pc(len(a['reach']),len(a['D'])),len(b['reach']),pc(len(b['reach']),len(b['D'])),a['people'],a['pright'],a['bounce']] for t in scored for a,b in [S[t]]])
W(which+'-people-named-only.csv',['tool','companies searched','anyone named','right person named','percent','right person named, ranked pick','why no email score','companies that would count if every email worked','percent, the most it could have scored'],
  [[NAME[t],len(a['D']),len(a['named']),len(a['right']),pc(len(a['right']),len(a['D'])),len(b['right']),NOEMAIL[t],len(a['could']),pc(len(a['could']),len(a['D']))] for t in tools if t in NOEMAIL for a,b in [S[t]]])
for key,fn in (('niche','by-niche'),('size','by-size'),('group','by-group')):
    G=sorted({c[key] for c in C.values()})
    W(f'{which}-{fn}.csv',['tool']+[f'{g} ({sum(c[key]==g for c in C.values())})' for g in G],[[NAME[t]]+[pc(sum(C[d][key]==g for d in S[t][0]['reach']),sum(C[d][key]==g for d in S[t][0]['D'])) for g in G] for t in scored])
W(which+'-results-by-company.csv',['tool','company website','niche','size','named anyone','right person named','reached','reached, ranked pick'],
  [[NAME[t],d,C[d]['niche'],C[d]['size'],int(d in a['named']),int(d in a['right']),int(d in a['reach']) if t not in NOEMAIL else '',int(d in b['reach']) if t not in NOEMAIL else ''] for t in tools for a,b in [S[t]] for d in sorted(a['D'])])
json.dump({NAME[t]:dict(searched=len(a['D']),reached=len(a['reach']),percent=pc(len(a['reach']),len(a['D'])),reached_ranked_pick=len(b['reach']),percent_ranked_pick=pc(len(b['reach']),len(b['D']))) for t in scored for a,b in [S[t]]},open(os.path.join(OUT,which+'-summary.json'),'w'),indent=1)
# facts about this run that the page's notes need (no names or emails)
def owed(t):   # lookups the tool accepted and never answered
    f=f'own/find_{t}.jsonl'; last={}
    if os.path.exists(f):
        for l in open(f): r=json.loads(l); last[r['k']]=r
    return sum(1 for r in last.values() if r.get('s')==202 and not r.get('fin'))
def late(t):   # lookups the tool answered only after its run had ended (marked "late" in its lookup file), and what they added to its score
    f=f'own/find_{t}.jsonl'; L={}
    if os.path.exists(f):
        for l in open(f):
            r=json.loads(l)
            if r.get('late'): L[r['k']]=r
    return dict(lookups=len(L),with_an_email=sum(1 for r in L.values() if r.get('cost',0)>0),answered_on=max(r['late'] for r in L.values()),
                companies_gained=len(S[t][0]['reach'])-len(stat(t,t,set(L))['reach'])) if L else None
json.dump(dict(openmart_route='its own API' if os.path.exists('out/openmart.jsonl') else 'Clay',openmart_companies_searched=len(comps('openmart')),lookups_never_answered={NAME[t]:n for t in tools if (n:=owed(t))},lookups_answered_late={NAME[t]:x for t in tools if (x:=late(t))}),open(os.path.join(OUT,which+'-notes.json'),'w'),indent=1)
for t in scored[:12]: a,b=S[t]; print(f"{NAME[t]:20}{len(a['D']):5}{len(a['reach']):5} {pc(len(a['reach']),len(a['D'])):5}% | ranked {pc(len(b['reach']),len(b['D'])):5}%")
