# Sites that refused our own crawler: read them through Parallel instead (up to 120 pages each, two levels of links).
import json,os,re,pathlib,urllib.request,urllib.error,urllib.parse,time,random,collections
from concurrent.futures import ThreadPoolExecutor
for f in (pathlib.Path('../../../.env'),pathlib.Path.home()/'.config/api-keys.env'):
    if f.exists():
        for l in f.read_text().splitlines():
            if '=' in l and not l.lstrip().startswith('#'): k,v=l.split('=',1); os.environ.setdefault(k.strip(),v.strip())
import os as _o
DT=_o.environ.get('DEEP_TOOL'); DF=DF if not DT else 'web/deep_'+DT.lower()+'.json'
W=json.load(open('web/emails_by_tool.json')); W={t:v for t,v in W.items() if not DT or t==DT}; R=json.load(open('web/onsite.json')); O=json.load(open(DF))
T=collections.defaultdict(set)
for t in W:
    for d in W[t]:
        for e in W[t][d]:
            if not (R[d+'|'+e]['site'] or R[d+'|'+e]['snip']): T[d].add(e)
BAD=[d for d,r in O.items() if not r['ok']]; print(len(BAD),'sites')
def extract(us):
    for a in range(4):
        try:
            x=urllib.request.urlopen(urllib.request.Request('https://api.parallel.ai/v1/extract',data=json.dumps({'urls':us,'advanced_settings':{'full_content':{'max_chars_per_result':80000},'links':True}}).encode(),headers={'x-api-key':os.environ['PARALLEL_API_KEY'],'Content-Type':'application/json','User-Agent':'python'}),timeout=180); return json.load(x).get('results') or []
        except urllib.error.HTTPError as e:
            if e.code in(401,402,403,422): print('REFUSED',e.code); os._exit(1)
        except Exception: pass
        time.sleep(2**a+random.random())
    return []
PRI=re.compile(r'contact|about|team|staff|people|location|leadership|our-|meet|directory|office|branch|agent|attorney|doctor|provider',re.I); SKIP=re.compile(r'\.(pdf|jpe?g|png|gif|svg|webp|zip|mp4|css|js|xml)(\?|$)',re.I)
def site(d):
    root=d.lower().replace('www.',''); want=set(T[d]); found={}; seen={'https://'+d+'/'}; q=['https://'+d+'/']; pages=0; okp=0
    while q and pages<120 and len(found)<len(want):
        b=q[:20]; q=q[20:]; pages+=len(b)
        for x in extract(b):
            okp+=1; t=((x.get('title') or '')+'\n'+(x.get('full_content') or '')+'\n'+'\n'.join(x.get('excerpts') or [])).lower().replace('%40','@').replace('[at]','@').replace('(at)','@')
            for e in want-set(found):
                if e in t: found[e]=dict(url=x.get('url'),how='page')
            for u in x.get('links') or []:
                u=u.split('#')[0]; h=urllib.parse.urlsplit(u).hostname or ''
                if (h==root or h.endswith('.'+root)) and u not in seen and not SKIP.search(u): seen.add(u); (q.insert(0,u) if PRI.search(u) else q.append(u))
    return d,dict(ok=2 if okp else 0,status={'parallel':okp},found=found,pages=pages)
with ThreadPoolExecutor(8) as ex:
    for d,r in ex.map(site,BAD): O[d]=r
json.dump(O,open(DF,'w')); print('read',sum(O[d]['ok']==2 for d in BAD),'pages',sum(O[d]['pages'] for d in BAD),'found',sum(len(O[d]['found']) for d in BAD))
for t in W:
    es=[(d,e) for d in W[t] if d in O for e in W[t][d] if e in T[d]]; print(t,'unfound after first pass',len(es),'found by deep check',sum(e in O[d]['found'] for d,e in es))
