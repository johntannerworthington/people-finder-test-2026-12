# Openmart's company email lookup (info@, office@ ...) on its own API key, for the website-email table.
# python3 web_openmart.py N   -> web/openmart.jsonl (one line per company), web/openmart_batches.jsonl
import json,os,sys,time,urllib.request,urllib.error
K=os.environ['OPENMART_API_KEY']; B='https://api.openmart.ai/api/v1/task'
def H(m,u,b=None):
    r=urllib.request.Request(B+u,method=m,data=json.dumps(b).encode() if b is not None else None,headers={'Authorization':'Bearer '+K,'Accept':'application/json','Content-Type':'application/json','User-Agent':'python'})
    for a in range(6):
        try: x=urllib.request.urlopen(r,timeout=120); return x.status,json.load(x)
        except urllib.error.HTTPError as e:
            if e.code in(429,500,502,503,504): time.sleep(5*(a+1)); continue
            return e.code,{'err':e.read()[:300].decode('utf8','replace')}
        except Exception as e: time.sleep(5*(a+1))
    return 0,{}
C=json.load(open('companies.json')); F='web/openmart.jsonl'; D={json.loads(l)['k'] for l in open(F)} if os.path.exists(F) else set()
BF='web/openmart_batches.jsonl'; OPEN=[json.loads(l) for l in open(BF)] if os.path.exists(BF) else []; sent={d for b in OPEN for d in b['ks']}
T=[c for c in C if c['domain'] not in D and c['domain'] not in sent][:int(sys.argv[1])]
for i in range(0,len(T),100):
    V=T[i:i+100]; s,j=H('POST','/batch/lookup_business_email',[dict(domain=c['domain'],company_name=c['name'],country='US',tracking_id=c['domain']) for c in V])
    if s not in(200,201,202) or 'batch_id' not in j: print('STOP',s,str(j)[:300]); break   # never resend when the answer is unknown
    b=dict(id=j['batch_id'],ks=[c['domain'] for c in V],t=time.time()); open(BF,'a').write(json.dumps(b)+'\n'); OPEN.append(b); print('sent',len(V),flush=True)
for b in OPEN:
    if all(k in D for k in b['ks']): continue
    for _ in range(360):
        s,j=H('GET',f"/batch/{b['id']}/status"); st=j.get('status') if isinstance(j.get('status'),dict) else j
        if st.get('batch_ready'): break
        time.sleep(10)
    ids=[]
    for q in('COMPLETED','ERRORED','FAILED'):
        s,j=H('GET',f"/batch/{b['id']}/task_ids?status={q}"); L=j if isinstance(j,list) else j.get('task_ids') or j.get('data') or []
        ids+=[(x if isinstance(x,str) else x.get('task_id') or x.get('id')) for x in L]
    n=0
    for t in dict.fromkeys(ids):
        s,j=H('GET','/'+t); k=j.get('tracking_id')
        if k and k not in D: open(F,'a').write(json.dumps(dict(k=k,s=s,j=j))+'\n'); D.add(k); n+=1
    print('batch',b['id'][:8],st,'saved',n,flush=True)
R=[json.loads(l) for l in open(F)]; em=[len((r['j'].get('data') or [])) for r in R]; print(len(R),'companies, with emails',sum(x>0 for x in em),'emails',sum(em))
