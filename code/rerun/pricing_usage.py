# What each tool bills on, counted from a run's raw answers. No names or emails leave the run folder.
#   cd private/rerun/run     && python3 ../../../code/rerun/pricing_usage.py owners   -> data/rerun/pricing-usage.csv
#   cd private/rerun/run_sm  && python3 ../../../code/rerun/pricing_usage.py sales    -> data/rerun/sales-pricing-usage.csv
import json,glob,os,collections,sys,csv
sys.path[:0]=['.']
import people as pp
SEARCH=sys.argv[1]; assert SEARCH in('owners','sales')
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','data','rerun',('' if SEARCH=='owners' else 'sales-')+'pricing-usage.csv')
U=collections.defaultdict(collections.Counter)
for f in sorted(glob.glob('out/*.jsonl')):
    t=f[4:-6]
    for l in open(f):
        r=json.loads(l); U[t]['run cost, micro-dollars']+=r.get('cost') or 0
        for s,j in((r.get('s'),r.get('j')),(r.get('s2'),r.get('j2'))):
            if s is None: continue
            U[t]['searches']+=1
            if s==200:
                try: U[t]['people returned']+=len(list(pp.rows(t,j) or []))
                except Exception: pass
for f in glob.glob('own/find_*.jsonl'):   # one lookup per person, however many times a failed call was sent again
    t=os.path.basename(f)[5:-6]; last={}
    for l in open(f): r=json.loads(l); last[r['k']]=r
    U[t]['email lookups']=len(last)
    own=json.load(open(f'own/{t}.json')) if os.path.exists(f'own/{t}.json') else {}
    A=[k for k,r in last.items() if r.get('alt')]   # looked up by the tool's second route (its own person id or the profile link) because its answer had no last name or link
    U[t]['lookups by second route']=len(A); U[t]['emails found by second route']=sum(1 for k in A if k in own)
for f in glob.glob('own/*.json'): U[os.path.basename(f)[:-5]]['emails found']=len(json.load(open(f)))
if os.path.exists('out/openmart.jsonl'):   # Openmart on its own API gives (and bills) the email with each person it returns: no separate lookups
    U['openmart']['emails found']=sum(1 for l in open('out/openmart.jsonl') for p in (json.loads(l)['j'].get('data') or []) if isinstance(p.get('email'),dict) and p['email'].get('email'))
    for k in('email lookups','lookups by second route','emails found by second route'): U['openmart'].pop(k,None)
for t in('openmart_clay','openmart_api'): U.pop(t,None)   # helper names for a route that is not the scored one
n=collections.Counter()
for l in open('lm/owners.jsonl'):   # ListMiner's answers for this search (the file has the same name in both run folders)
    for p in ((json.loads(l).get('r') or {}).get('results') or []):
        if p.get('email'): n['generic' if (p.get('email_type') or '').lower()=='generic' else 'person']+=1
U['listminer']['emails found']=n['person']; U['listminer']['generic inbox emails']=n['generic']
st=collections.Counter(); LP=[f for f in('lp/first.jsonl','lp/titles.jsonl') if os.path.exists(f)]
for f in LP:
    for l in open(f):
        s=(json.loads(l)['j'].get('stats') or {})
        for k in('owner_names_found','owner_emails_found','general_emails_found'): st[k]+=s.get(k,0)
if LP: U['localpipe'].update({'searches':sum(1 for f in LP for _ in open(f)),'names found (all searches)':st['owner_names_found'],'emails found (all searches)':st['owner_emails_found'],'business emails found':st['general_emails_found']})
K=['searches','people returned','email lookups','emails found','lookups by second route','emails found by second route','generic inbox emails','names found (all searches)','emails found (all searches)','business emails found','run cost, micro-dollars']
with open(OUT,'w',newline='') as f:
    w=csv.writer(f); w.writerow(['tool key']+K)
    for t in sorted(U): w.writerow([t]+[U[t].get(k,'') for k in K])
print(SEARCH,len(U),'tools ->',os.path.normpath(OUT)); print({t:dict(U[t]) for t in('listminer','localpipe','surfe','forager','crawl4ai') if t in U})
