# LocalPipe through its MCP server: plain JSON-RPC over HTTP
import json,os,urllib.request,urllib.error,itertools
U='https://mcp.localpipe.io/mcp'; N=itertools.count(1); SID=[None]
def rpc(m,p=None,note=False):
    b=dict(jsonrpc='2.0',method=m,params=p or {})
    if not note: b['id']=next(N)
    h={'Content-Type':'application/json','Accept':'application/json, text/event-stream','Authorization':'Bearer '+os.environ['LOCALPIPE_API_KEY'],'User-Agent':'python'}
    if SID[0]: h['Mcp-Session-Id']=SID[0]
    try: r=urllib.request.urlopen(urllib.request.Request(U,data=json.dumps(b).encode(),headers=h),timeout=180)
    except urllib.error.HTTPError as e: return dict(http=e.code,body=e.read()[:600].decode('utf8','replace'))
    SID[0]=r.headers.get('Mcp-Session-Id') or SID[0]; t=r.read().decode()
    if t.lstrip().startswith('{'): return json.loads(t)
    L=[json.loads(x[5:]) for x in t.splitlines() if x.startswith('data:')]; return L[-1] if L else {}
def init():
    r=rpc('initialize',dict(protocolVersion='2025-06-18',capabilities={},clientInfo=dict(name='python',version='1'))); rpc('notifications/initialized',note=True); return r
def call(n,a): return rpc('tools/call',dict(name=n,arguments=a))
import time,threading,sys
from concurrent.futures import ThreadPoolExecutor
def txt(r):
    t=((r.get('result') or {}).get('content') or [{}])[0].get('text') or json.dumps(r); i=t.find('{'); s=t[:i].strip()
    try: return s,json.loads(t[i:])
    except Exception: return s,dict(raw=t[:500])
def bal(): return txt(call('get_usage',{}))[1].get('credits_remaining')
def one(c,title=None,li=True):
    a=dict(business_name=c['name'],business_website=c['domain'],want_name=True,want_email=True,want_phone=False,want_general_email=True,want_linkedin=li)
    if title: a['decision_maker_title']=title
    for k in range(8):
        try: s,j=txt(call('enrich',a))
        except Exception as e: s,j=type(e).__name__,{}
        if j.get('job_id'): break
        if '402' in s or '401' in s: return dict(k=c['domain'],s=s,j=j)
        time.sleep(3*1.7**k)
    if not j.get('job_id'): return dict(k=c['domain'],s=s,j=j)
    t=time.time()
    while time.time()-t<900:
        time.sleep(6)
        try: s,r=txt(call('get_job_results',dict(job_id=j['job_id'])))
        except Exception: continue
        if str(r.get('status')).lower() in('completed','complete','done','failed','cancelled','error'): return dict(k=c['domain'],s=200,j=r,sec=round(time.time()-t))
    return dict(k=c['domain'],s=0,j=dict(timeout=j['job_id']))
def run(S,f,title,n=20,cap=None):
    D={}
    if os.path.exists(f):
        for l in open(f): r=json.loads(l); D[r['k']]=r
    b0=bal(); T=[c for c in S if D.get(c['domain'],{}).get('s')!=200]; L=threading.Lock(); m=[0]; stop=threading.Event(); print(len(T),'to do, balance cents',b0,flush=True)
    def go(c):
        if stop.is_set(): return
        r=one(c,title(c))
        with L:
            open(f,'a').write(json.dumps(r)+'\n'); m[0]+=1
            if '401' in str(r['s']) or '402' in str(r['s']): stop.set(); print('STOP',r['s'],flush=True); return   # key refused or no credit
            if m[0]%50==0:
                b=bal()
                if b is None: stop.set(); print('STOP no balance',flush=True); return
                print(m[0],'spent cents',b0-b,flush=True)
                if cap and b0-b>cap: stop.set(); print('STOP cap')
    with ThreadPoolExecutor(n) as e: list(e.map(go,T))
    print('END spent cents',b0-bal())

if __name__=='__main__':
    init(); C=json.load(open('companies.json')); run(C,'out/localpipe.jsonl',lambda c:None,n=20,cap=3000)
