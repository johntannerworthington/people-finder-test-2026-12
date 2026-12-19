# Some tools were asked for 3 people per company and some for 10. A tool asked for 10 has spare people: when one of its
# first 3 has a job title we ruled out (like "assistant"), the next person takes the place. A tool asked for 3 has none.
# This counts, per tool, how many companies it reached only because of a spare person. No names or emails are written.
#   cd private/rerun/run     && python3 ../../../code/rerun/spares.py owners   -> data/rerun/owners-spare-people.csv
#   cd private/rerun/run_sm  && python3 ../../../code/rerun/spares.py sales    -> data/rerun/sales-spare-people.csv
import json,os,re,glob,sys,csv; sys.path[:0]=['.','check']
import people as pp
from score import R,rec
from persons import key,toks,samef
from names import NAME
which=sys.argv[1]; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','data','rerun',which+'-spare-people.csv')
C=pp.C; BB=json.load(open('check/bb.json')); OWN={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob('own/*.json')}
OKS=('right','not believable'); ok=lambda e:bool(e) and BB.get(e,{}).get('r') in('deliverable','risky')
RAW={}
def take(tool,d,L):   # the same two steps as people.py: drop repeats, then drop ruled-out titles
    bad=re.compile(r'\b('+'|'.join(pp.EXC[C[d]['niche']])+r')',re.I); seen=set(); A=[]
    for n,ti,li,co in L:
        if not n or not str(n).strip() or str(n).lower() in seen: continue
        seen.add(str(n).lower()); A.append((str(n).strip(),bool(ti and bad.search(ti))))
    RAW.setdefault(tool,{})[d]=([n for n,b in A if not b][:3],[n for n,b in A[:3] if not b],len(A))   # with spares, without spares, people returned
for f in sorted(glob.glob('out/*.jsonl')):
    t=f[4:-6]
    for d,r in pp.raw(t).items():
        L=list(pp.rows(t,r['j']) or []) if r['s']==200 else []
        if r.get('s2')==200: L+=list(pp.rows(t,r['j2']) or [])
        take(t,d,L)
api=os.path.exists('out/openmart.jsonl')
for pat,names in(('clay/raw_*.json',('clay','surfe','forager')),('clay_om/raw_*.json',('openmart',))):
    for f in glob.glob(pat):
        d=os.path.basename(f)[4:-5]; j=json.load(open(f)); N=j['nodes']; N=N.values() if isinstance(N,dict) else N
        if d not in C: continue
        for x in N:
            nm=x.get('name') or x.get('nodeName'); P=((x.get('output') or x.get('outputs') or {}).get('result') or {}).get('people') or []
            if nm in names and not (nm=='openmart' and api): take(nm,d,[(p.get('fullName') or p.get('full_name') or p.get('name'),p.get('jobTitle') or p.get('job_title') or p.get('title'),p.get('linkedInUrl') or p.get('linkedin_url') or p.get('url'),p.get('companyName') or p.get('org')) for p in P])
for d,r in {r['k']:r['r'] for r in map(json.loads,open('lm/owners.jsonl')) if r['r']}.items():
    take('listminer',d,[(p.get('full_name'),p.get('position'),p.get('linkedin_url'),'') for p in r.get('results') or [] if p.get('full_name')])
def same(t,name,p):   # is this raw name the person in record p? Apollo hides most of the last name, so it is matched the way persons.py does it
    if t=='apollo':
        if p.get('hidden'): return p['names']==[name]
        tk=name.split(); f=toks(tk[0])[0] if tk and toks(tk[0]) else ''; m=re.match(r"([^*]*)\*+(.*)",tk[-1].lower()) if len(tk)>1 else None
        if m: return any(len(q)==2 and samef(q[0],f) and q[1].startswith(re.sub('[^a-z]','',m.group(1))) and q[1].endswith(re.sub('[^a-z]','',m.group(2))) for q in p['keys'])
    k=key(name); return any(tuple(q)==k for q in p['keys'])
def reach(t,d,names):
    O=OWN.get(t,{})
    return any(s in OKS and ok(O.get(i)) and any(same(t,n,rec(t,i)) for n in names) for i,s in R[t].get(d,[]))
rows=[]
for t,D in RAW.items():
    if t not in OWN or t not in NAME or t not in R: continue
    D={d:v for d,v in D.items() if not (t=='apollo' and C[d]['source']=='Apollo')}
    full=sum(reach(t,d,w) for d,(w,wo,n) in D.items()); cut=sum(reach(t,d,wo) for d,(w,wo,n) in D.items())
    rows.append([NAME[t],full-cut,sum(1 for w,wo,n in D.values() if len(wo)<min(3,n)),sum(n>3 for w,wo,n in D.values()),max((n for w,wo,n in D.values()),default=0)])
rows.sort(key=lambda r:(-r[1],-r[2]))
with open(OUT,'w',newline='') as f:
    w=csv.writer(f); w.writerow(['tool','companies gained from spare people','companies where one of its first 3 people had a ruled-out job title','companies where it returned more than 3 people','most people it returned for one company']); w.writerows(rows)
print(which,'->',os.path.normpath(OUT))
for r in rows: print(str(r[1]).rjust(4),r[0].ljust(19),str(r[2]).rjust(5),str(r[3]).rjust(5),str(r[4]).rjust(4))
