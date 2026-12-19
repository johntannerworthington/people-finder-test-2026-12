# QuickEnrich, Blitz and AI Ark on their own keys -> out_direct.json
import json,os,time,urllib.request,urllib.parse,urllib.error,threading
def call(m,u,h,b=None,tries=5):
    for i in range(tries):
        r=urllib.request.Request(u,method=m,data=json.dumps(b).encode() if b is not None else None,headers={'Content-Type':'application/json','Accept':'application/json','User-Agent':'python-client',**h})
        try:
            with urllib.request.urlopen(r,timeout=120) as x: return x.status,json.load(x)
        except urllib.error.HTTPError as e:
            t=e.read().decode(errors='replace')
            if e.code in(429,500,502,503,504) and i<tries-1: time.sleep(float(e.headers.get('Retry-After') or 3*(i+1))); continue
            try: return e.code,json.loads(t)
            except Exception: return e.code,{'text':t[:300]}
        except Exception as e:
            if i==tries-1: return 0,{'text':type(e).__name__}
            time.sleep(3)
class Rate:
    def __init__(s,n): s.g=1/n; s.t=0; s.l=threading.Lock()
    def wait(s):
        with s.l: w=max(0,s.t-time.time()); s.t=max(time.time(),s.t)+s.g
        time.sleep(w)
RT=dict(quickenrich=Rate(8),blitz=Rate(4),aiark=Rate(3))
QH={'Authorization':'Bearer '+os.environ.get('QUICKENRICH_API_KEY','')}; BH={'x-api-key':os.environ.get('BLITZ_API_KEY','')}; AH={'X-TOKEN':os.environ.get('AIARK_API_KEY','')}
A='https://api.ai-ark.com/api/developer-portal'; Bz='https://api.blitz-api.ai'
def quickenrich(p):
    RT['quickenrich'].wait(); return [call('GET','https://app.quickenrich.io/api/employees/search?'+urllib.parse.urlencode(dict(first_name=p['first'],last_name=p['last'],company_url=p['domain'])),QH)]
def blitz(p):
    RT['blitz'].wait(); o=[call('POST',Bz+'/v2/identity/person-match',BH,dict(first_name=p['first'],last_name=p['last'],company_domain=p['domain']))]; u=((o[0][1] or {}).get('match') or {}).get('linkedin_url')
    if u: RT['blitz'].wait(); o.append(call('POST',Bz+'/v2/enrichment/email',BH,dict(person_linkedin_url=u)))
    return o
def balances(): return dict(blitz=call('GET',Bz+'/v2/account/key-info',BH),aiark=call('GET',A+'/v1/payments/credits',AH))
def arks(p):
    RT['aiark'].wait(); return call('POST',A+'/v1/people',AH,dict(page=0,size=1,account=dict(domain=dict(any=dict(include=[p['domain']]))),contact=dict(fullName=dict(any=dict(include=dict(mode='SMART',content=[p['first']+' '+p['last']]))))))
def arkx(b): RT['aiark'].wait(); return call('POST',A+'/v2/people/export/single',AH,b)
def aiark(p):
    o=[arks(p)]; c=(o[0][1] or {}).get('content') or []
    if c: o.append(arkx(dict(id=c[0]['id'])))
    return o

if __name__=='__main__':
    import concurrent.futures as cf,sys
    P=json.load(open('people.json')); f='out_direct.json'; O=json.load(open(f)) if os.path.exists(f) else {}
    for n in sys.argv[1].split(',') if len(sys.argv)>1 else ('quickenrich','blitz','aiark'):
        fn=globals()[n]; T=[p for p in P if n+'|'+p['k'] not in O]
        with cf.ThreadPoolExecutor(4) as ex:
            for p,x in zip(T,ex.map(fn,T)):
                if any(s in(401,402,403) for s,_ in x): print(n,'STOP',x[-1][0],str(x[-1][1])[:200]); ex.shutdown(cancel_futures=True); break
                O[n+'|'+p['k']]=x
        json.dump(O,open(f,'w')); print(n,sum(k.startswith(n+'|') for k in O),'done')
