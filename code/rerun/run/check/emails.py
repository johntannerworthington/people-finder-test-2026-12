# same email finder for everyone: Findymail once per unique person (name + company website), then BounceBan on what it finds
import json,os,sys,threading,time,urllib.request,urllib.error,collections; sys.path[:0]=['.','check']
from concurrent.futures import ThreadPoolExecutor
F='check/findymail.jsonl'; D={}
if os.path.exists(F):
    for l in open(F): r=json.loads(l); D[r['id']]=r
L=threading.Lock(); n=[0,0]; stop=threading.Event()
def H(u,m,b,h):
    r=urllib.request.Request(u,method=m,data=json.dumps(b).encode() if b else None,headers={'Content-Type':'application/json','Accept':'application/json','User-Agent':'python',**h})
    for a in range(40):   # the connection drops at times: wait and try again, up to about 20 minutes
        try: x=urllib.request.urlopen(r,timeout=120); return x.status,json.load(x)
        except urllib.error.HTTPError as e: return e.code,{}
        except (urllib.error.URLError,TimeoutError,ConnectionError,OSError,ValueError):
            if a==39: raise
            time.sleep(min(30,3*(a+1)))
FH={'Authorization':'Bearer '+os.environ['FINDYMAIL_API_KEY']}; BH={'Authorization':os.environ['BOUNCEBAN_API_KEY']}
credits=lambda:H('https://app.findymail.com/api/credits','GET',None,FH)[1]
def find(x):
    i,name,d=x
    for a in range(6):
        if stop.is_set(): return
        try: s,j=H('https://app.findymail.com/api/search/name','POST',{'name':name,'domain':d},FH)
        except Exception: s,j=0,{}
        if s in(0,429,500,502,503,504): time.sleep(3*(a+1)); continue
        break
    if s in(401,402,403): stop.set(); print('STOP',s); return
    e=((j.get('contact') or {}).get('email') or '').lower()
    if s in(200,404,422,400,423):
        with L: open(F,'a').write(json.dumps(dict(id=i,s=s,email=e))+'\n'); n[0]+=1; n[1]+=bool(e); (n[0]%500==0) and print(n,flush=True)
def bb(E):
    B=json.load(open('check/bb.json')) if os.path.exists('check/bb.json') else {}; todo=sorted(set(E)-set(B))
    for i in range(0,len(todo),2000):
        t=H('https://api.bounceban.com/v1/verify/bulk','POST',{'emails':todo[i:i+2000]},BH)[1]['id']
        while H('https://api.bounceban.com/v1/verify/bulk/status?id='+t,'GET',None,BH)[1].get('status')!='finished': time.sleep(8)
        cur=''
        while True:
            j=H('https://api.bounceban.com/v1/verify/bulk/dump?id='+t+'&page_size=1000'+('&cursor='+cur if cur else ''),'GET',None,BH)[1]
            for x in j.get('items') or []: B[x['email'].lower()]={'r':x.get('result'),'ca':bool(x.get('is_accept_all'))}
            if not j.get('items') or not j.get('cursor') or j['cursor']==cur: break
            cur=j['cursor']
        B0=json.load(open('check/bb.json')) if os.path.exists('check/bb.json') else {}; B0.update(B); B=B0; json.dump(B,open('check/bb.json.tmp','w')); os.replace('check/bb.json.tmp','check/bb.json')   # another check may have written meanwhile
    print('bounceban',len(todo),collections.Counter(B[e]['r'] for e in E if e in B)); return B
if __name__=='__main__':
    from judge import P,pid
    ST=json.load(open('check/status.json')); want=set(sys.argv[1].split(','))
    X={pid(p):(pid(p),max(p['names'],key=lambda z:(len(z.split())==2,len(z))),p['domain']) for p in P if not p.get('hidden') and ST.get(pid(p),{}).get('s') in want}
    T=[x for i,x in X.items() if i not in D]; T=T[:int(sys.argv[2])] if len(sys.argv)>2 else T; c0=credits(); print(len(X),'people',len(T),'to do',c0,flush=True)
    with ThreadPoolExecutor(60) as e: list(e.map(find,T))
    print(n,c0,credits()); R=[json.loads(l) for l in open(F)]; bb({r['email'] for r in R if r['email']})
