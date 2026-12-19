# LocalPipe returns one person per search, so it gets one search per title, in our title-list order, until it has named 3 different people (or the list ends).
# python3 lp_titles.py owners|sales  (run from the run folder) -> out/localpipe_titles.jsonl, one line per (company, title)
import json,os,sys,time,threading,lp
from concurrent.futures import ThreadPoolExecutor
from titles import T
CAP=int(sys.argv[2]) if len(sys.argv)>2 else 4000; C=json.load(open('companies.json')); F='out/localpipe_titles.jsonl'
while sum(1 for _ in open('out/localpipe.jsonl'))<len(C) and sys.argv[1]=='owners': time.sleep(30)   # wait for the first pass
first={}
if os.path.exists('out/localpipe.jsonl'):
    for l in open('out/localpipe.jsonl'): r=json.loads(l); first[r['k']]=r
D={}
if os.path.exists(F):
    for l in open(F):
        r=json.loads(l)
        if r['s']==200: D[r['k'],r['title']]=r
def name(r):
    x=((r or {}).get('j') or {}).get('records') or [{}]; n=(x[0].get('owner_name') or '').strip().lower(); return n if n and n!='not found' else None
lp.init(); b0=lp.bal(); L=threading.Lock(); stop=threading.Event(); m=[0]; print('balance',b0,flush=True)
def go(c):
    got={name(first.get(c['domain']))}-{None}
    for t in T[c['niche']]:
        if len(got)>=3 or stop.is_set(): return
        r=D.get((c['domain'],t))
        if not r:
            a=dict(business_name=c['name'],business_website=c['domain'],want_name=True,want_email=True,want_phone=False,want_general_email=False,want_linkedin=True,decision_maker_title=t)
            r=lp.one(c,t) if False else None
            j={}; s=''
            for k in range(8):
                try: s,j=lp.txt(lp.call('enrich',a))
                except Exception as e: s,j=type(e).__name__,{}
                if j.get('job_id') or '402' in s or '401' in s: break
                time.sleep(3*1.7**k)
            if not j.get('job_id'):
                if '402' in s or '401' in s: stop.set(); print('STOP',s,flush=True)
                return
            t0=time.time(); r=dict(k=c['domain'],title=t,s=0,j=dict(timeout=j['job_id']))
            while time.time()-t0<900:
                time.sleep(6)
                try: s2,x=lp.txt(lp.call('get_job_results',dict(job_id=j['job_id'])))
                except Exception: continue
                if str(x.get('status')).lower() in('completed','complete','done','failed','cancelled','error'): r=dict(k=c['domain'],title=t,s=200,j=x); break
            with L:
                open(F,'a').write(json.dumps(r)+'\n'); m[0]+=1
                if m[0]%200==0:
                    b=lp.bal(); print(m[0],'calls, credits used',b0-b,flush=True)
                    if b is None or b0-b>CAP: stop.set(); print('STOP cap',flush=True)
        if name(r): got.add(name(r))
with ThreadPoolExecutor(120) as e: list(e.map(go,C))
print('END calls',m[0],'credits used',b0-lp.bal())
