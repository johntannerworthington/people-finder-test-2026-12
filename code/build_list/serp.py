import json,os,sqlite3,threading,time,random,concurrent.futures as cf,urllib.request,urllib.error
K=os.environ['SERPER_API_KEY']; H=os.path.dirname(os.path.abspath(__file__)); L=threading.Lock()
db=sqlite3.connect(H+'/serper.sqlite',check_same_thread=False); db.execute('create table if not exists c(k text primary key,r text)')
def one(ep,body):
    k=ep+json.dumps(body,sort_keys=True)
    with L: r=db.execute('select r from c where k=?',(k,)).fetchone()
    if r: return json.loads(r[0])
    for i in range(5):
        try:
            q=urllib.request.Request('https://google.serper.dev/'+ep,json.dumps(body).encode(),{'X-API-KEY':K,'Content-Type':'application/json'})
            t=urllib.request.urlopen(q,timeout=40).read().decode()
            with L: db.execute('insert or replace into c values(?,?)',(k,t)); db.commit()
            return json.loads(t)
        except urllib.error.HTTPError as e:
            if e.code in(400,401,402,403): raise SystemExit(f'serper {e.code} {e.read()[:200]}')
        except Exception: pass
        time.sleep(2**i+random.random())
    return {}
def many(jobs,n=60):
    with cf.ThreadPoolExecutor(n) as ex: return list(ex.map(lambda j:one(*j),jobs))
