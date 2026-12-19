# Openmart was reached two ways for the owners search: through Clay (its search there takes no job titles) and, for part of the
# companies picked at random, on its own API with our job titles. This compares the two on the same companies.
# The own-API people were checked like everyone else's, in a copy of the run's data, so the scored data did not move.
#   cd private/rerun/run && python3 ../../../code/rerun/openmart_routes.py   -> data/rerun/openmart-two-routes.json  (counts only)
import json,os,sys,math; sys.path[:0]=['.','check']
from fractions import Fraction
from score import R,C,pid            # the scored data: Openmart through Clay
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','data','rerun','openmart-two-routes.json')
BB=json.load(open('check/bb.json')); OKS=('right','not believable'); ok=lambda e:bool(e) and BB.get(e,{}).get('r') in('deliverable','risky')
ROWS=[json.loads(l) for l in open('om_api/openmart_api.rows.jsonl')]; A={r['k'] for r in ROWS}&set(C)
PW=json.load(open('persons.with-omapi.json')); SW=json.load(open('check/status.with-omapi.json')); OA=json.load(open('own_with_omapi/openmart_api.json'))   # the copy with the own-API people in it
api={p['domain'] for p in PW if 'openmart_api' in p['tools'] and p['domain'] in A and SW.get(pid(p),{}).get('s') in OKS and ok(OA.get(pid(p)))}
OC=json.load(open('own/openmart.json')); clay={d for d,L in R['openmart'].items() if d in A and any(s in OKS and ok(OC.get(i)) for i,s in L)}
x=len(api-clay); y=len(clay-api); n=x+y; p=1.0 if not n else min(1.0,2*sum(math.comb(n,i) for i in range(min(x,y)+1))/2**n)
G=sorted({c['group'] for c in C.values()})
out=dict(search='owners',companies=len(A),how_the_companies_were_picked='at random',
    people_returned_by_its_own_api=sum(len(r['j'].get('data') or []) for r in ROWS if r['k'] in A),
    emails_returned_by_its_own_api=sum(1 for r in ROWS if r['k'] in A for q in (r['j'].get('data') or []) if isinstance(q.get('email'),dict) and q['email'].get('email')),
    reached_on_its_own_api=len(api),reached_through_clay=len(clay),percent_on_its_own_api=int(Fraction(1000*len(api),len(A))+Fraction(1,2))/10,percent_through_clay=int(Fraction(1000*len(clay),len(A))+Fraction(1,2))/10,
    only_on_its_own_api=x,only_through_clay=y,chance_gap_is_luck=round(p,3),
    by_group={g:dict(companies=sum(C[d]['group']==g for d in A),reached_on_its_own_api=sum(C[d]['group']==g for d in api),reached_through_clay=sum(C[d]['group']==g for d in clay)) for g in G})
json.dump(out,open(OUT,'w'),indent=1); print(json.dumps(out))
