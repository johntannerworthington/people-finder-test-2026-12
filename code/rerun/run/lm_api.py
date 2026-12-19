# ListMiner through its real API, exactly what a customer gets. Same companies, titles and exclude words as everyone; LinkedIn + team page, up to 3 people from each.
import json,os,sys,time,threading,urllib.request,urllib.error,collections,random
from concurrent.futures import ThreadPoolExecutor
B=os.environ['LISTMINER_BASE'].rstrip('/'); K=os.environ['LISTMINER_API_KEY']; L=threading.Lock(); STOP=threading.Event()
def http(m,p,b=None):
    q=urllib.request.Request(B+p,data=json.dumps(b).encode() if b else None,method=m,headers={'X-API-Key':K,'Content-Type':'application/json','User-Agent':'python'})
    try: r=urllib.request.urlopen(q,timeout=90); return r.status,json.load(r),r.headers
    except urllib.error.HTTPError as e:
        t=e.read()[:1500].decode('utf8','replace'); return e.code,t,e.headers
    except Exception as e: return 0,repr(e)[:300],{}
def bal(): return http('GET','/batch/balance')[1]['tokens_remained']
def load(f): return [json.loads(l) for l in open(f)] if os.path.exists(f) else []
def save(f,r):
    with L: open(f,'a').write(json.dumps(r)+'\n')
def run(C,T,EXC,out,limit=None):
    jobs=out+'_jobs.jsonl'; res=out+'.jsonl'; D={r['k'] for r in load(res)}; fin={r['job'] for r in load(res)}
    J=[j for j in load(jobs) if j['job'] not in fin and time.time()-j['t']<86000]; busy={k for j in J for k in j['ks']}
    g=collections.defaultdict(list)
    for c in C:
        if c['domain'] not in D and c['domain'] not in busy: g[c['niche']].append(c)
    S=[(n,v[i:i+25]) for n,v in g.items() for i in range(0,len(v),25)]; random.Random(1).shuffle(S); S=S[:limit] if limit else S
    b0=bal(); print(len(D),'done,',len(J),'open jobs,',sum(len(v) for _,v in S),'companies in',len(S),'batches, tokens',b0,flush=True)
    def collect(j):
        t=time.time(); last=None
        while time.time()-t<5400:
            s,r,h=http('GET',f"/batch/super/{j['job']}?wait_seconds=25")
            if s!=200:
                if s in(401,403): STOP.set(); print('STOP key refused',s,flush=True); return
                print('poll',s,str(r)[:150],flush=True); time.sleep(float((h or {}).get('Retry-After') or 10)); continue
            if r['status']!=last: last=r['status']
            if r['status'] in('COMPLETED','COMPLETED_WITH_ERRORS'):
                by={x['url'].split('//')[-1].strip('/').lower():x for x in r['results']}
                for k in j['ks']:
                    x=by.get(k)
                    if x is None: print('missing',k,flush=True); continue
                    save(res,dict(k=k,job=j['job'],r=x))
                print(time.strftime('%H:%M:%S'),r['status'],len(j['ks']),'companies',round(time.time()-j['t']),'s tokens',r.get('tokens_spent'),flush=True); return
            if r['status']=='FAILED': print('FAILED',j['job'],str(r.get('error'))[:200],flush=True); save(res,dict(k='_failed',job=j['job'],r=None)); return
        print('gave up waiting',j['job'],flush=True)
    def go(x):
        n,v=x
        while not STOP.is_set():
            s,r,h=http('POST','/batch/super',dict(items=[dict(url='https://'+c['domain']+'/',company_name=c['name']) for c in v],sources=['LINKEDIN','TEAM_PAGE'],titles=T[n][:10],exclude_titles=EXC[n],people_per_company=3,team_people_per_site=3))
            if s==202: break
            if s==429 or s>=500 or s==0: time.sleep(float((h or {}).get('Retry-After') or 15)); continue   # s==0: the connection dropped. A lost batch can't be collected, so it is sent again; nobody sees the lost answer
            STOP.set(); print('STOP',s,str(r)[:400],flush=True); return     # never resend when the answer is unknown
        else: return
        j=dict(job=r['job_id'],ks=[c['domain'] for c in v],t=time.time()); save(jobs,j); collect(j)
    with ThreadPoolExecutor(5) as e: list(e.map(collect,J)); list(e.map(go,S))
    print('END tokens spent',b0-bal(),'answers',len(load(res)),flush=True)
