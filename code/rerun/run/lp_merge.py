# LocalPipe: put its first answer and its one-per-title answers into one list per company, in the order the searches ran
# (the plain owner search first, then our title list top to bottom). Raw answers stay in lp/. -> out/localpipe.jsonl
import json,os,shutil,collections
from titles import T
os.makedirs('lp',exist_ok=True)
if not os.path.exists('lp/first.jsonl'): shutil.move('out/localpipe.jsonl','lp/first.jsonl'); shutil.move('out/localpipe_titles.jsonl','lp/titles.jsonl')
C=json.load(open('companies.json')); nf=lambda v: v if v and v!='not found' else None; rec=lambda r:(r['j'].get('records') or [{}])[0]
F={}; TT=collections.defaultdict(dict)
for l in open('lp/first.jsonl'): r=json.loads(l); F[r['k']]=r
for l in open('lp/titles.jsonl'):
    r=json.loads(l)
    if r['s']==200: TT[r['k']][r['title']]=r
with open('out/localpipe.jsonl','w') as f:
    for c in C:
        d=c['domain']; P=[]; biz=None
        for title,r in [('Owner',F.get(d))]+[(t,TT[d].get(t)) for t in T[c['niche']]]:
            if not r or r['s']!=200: continue
            x=rec(r); biz=biz or nf(x.get('business_email'))
            if nf(x.get('owner_name')): P.append(dict(name=x['owner_name'],title=title,linkedin=nf(x.get('owner_linkedin_url')),email=nf(x.get('owner_email'))))
        f.write(json.dumps(dict(k=d,s=200,cost=0,j=dict(people=P,business_email=biz)))+'\n')
