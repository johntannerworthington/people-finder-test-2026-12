# Is each company email a tool gave really on the company's website?
# 1) Google (Serper): site:<domain> "<email>"   2) read the site itself (Parallel): homepage, contact/about pages, and the pages Google pointed at.
# python3 web_onsite.py [N companies]  -> web/onsite.json (private: holds emails)
import json,os,sys,re,sqlite3,time,random,pathlib,urllib.request,urllib.error,collections
from concurrent.futures import ThreadPoolExecutor
for f in (pathlib.Path('../../../.env'),pathlib.Path.home()/'.config/api-keys.env'):
    if f.exists():
        for l in f.read_text().splitlines():
            if '=' in l and not l.lstrip().startswith('#'): k,v=l.split('=',1); os.environ.setdefault(k.strip(),v.strip())
W=json.load(open('web/emails_by_tool.json')); N=int(sys.argv[1]) if len(sys.argv)>1 else 10**9
DOMS=sorted({d for t in W for d in W[t]})[:N]; PAIRS=sorted({(d,e) for t in W for d in W[t] if d in DOMS for e in W[t][d]})
db=sqlite3.connect('web/onsite_cache.sqlite',check_same_thread=False); db.execute('CREATE TABLE IF NOT EXISTS c (k TEXT PRIMARY KEY, j TEXT)')
import threading; L=threading.Lock(); fails=collections.Counter()
def get(k):
    with L: r=db.execute('SELECT j FROM c WHERE k=?',(k,)).fetchone()
    return json.loads(r[0]) if r else None
def put(k,j):
    with L: db.execute('INSERT OR REPLACE INTO c VALUES (?,?)',(k,json.dumps(j))); db.commit()
def post(url,h,b,stop=(401,402,403)):
    for a in range(5):
        try:
            x=urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(b).encode(),headers={**h,'Content-Type':'application/json','User-Agent':'python'}),timeout=180); return json.load(x)
        except urllib.error.HTTPError as e:
            if e.code in stop: print('REFUSED',url,e.code,e.read()[:200]); os._exit(1)
            if e.code<500 and e.code!=429: return {'_bad':e.code}
        except Exception: pass
        time.sleep(min(30,2**a+random.random()))
    return None
def goog(p):
    d,e=p; k='g|'+d+'|'+e
    if get(k) is None:
        j=post('https://google.serper.dev/search',{'X-API-KEY':os.environ['SERPER_API_KEY']},{'q':f'site:{d} "{e}"','gl':'us','hl':'en','autocorrect':False})
        if j is None: fails['serper']+=1; return
        put(k,[dict(link=o.get('link'),s=(o.get('title') or '')+' '+(o.get('snippet') or '')) for o in j.get('organic') or []])
norm=lambda u:(lambda x:(x[4:] if x.startswith('www.') else x).rstrip('/'))(u.lower().split('://',1)[-1].split('#')[0])
def fetch(us):
    us=[u for u in dict.fromkeys(us) if get('p|'+norm(u)) is None]
    def batch(b):
        j=post('https://api.parallel.ai/v1/extract',{'x-api-key':os.environ['PARALLEL_API_KEY']},{'urls':b,'advanced_settings':{'full_content':{'max_chars_per_result':80000},'links':True}},stop=(401,402,403,422))
        if not j or '_bad' in j: fails['parallel']+=1; return
        got={norm(x.get('url','')):x for x in j.get('results') or []}; err={norm(x.get('url','')) for x in j.get('errors') or []}
        for u in b:
            x=got.get(norm(u))
            if x: put('p|'+norm(u),dict(ok=1,t=((x.get('title') or '')+'\n'+(x.get('full_content') or '')+'\n'+'\n'.join(x.get('excerpts') or [])),links=(x.get('links') or [])[:400]))
            else: put('p|'+norm(u),dict(ok=0,t='',links=[]))
    print('fetch',len(us),flush=True)
    with ThreadPoolExecutor(8) as ex: list(ex.map(batch,[us[i:i+20] for i in range(0,len(us),20)]))
print(len(DOMS),'companies',len(PAIRS),'emails'); 
with ThreadPoolExecutor(40) as ex: list(ex.map(goog,PAIRS))
home={d:'https://'+d+'/' for d in DOMS}; gl={p:[o['link'] for o in (get('g|'+p[0]+'|'+p[1]) or [])[:2] if o.get('link')] for p in PAIRS}
fetch(list(home.values())+[u for p in PAIRS for u in gl[p]])
PG=re.compile(r'contact|about|team|staff|people|location|leadership|our-|meet|directory|office|connect|reach|support',re.I); sub={}
for d in DOMS:
    h=get('p|'+norm(home[d])) or {}; ls=[u for u in h.get('links') or [] if d.lower().replace('www.','') in u.lower() and PG.search(u.split('://',1)[-1].split('/',1)[-1] if '/' in u.split('://',1)[-1] else '') and not re.search(r'\.(pdf|jpg|png|zip)$',u,re.I)]
    ls=sorted(dict.fromkeys(ls),key=lambda u:(0 if re.search('contact',u,re.I) else 1,len(u)))[:5]
    sub[d]=ls or ['https://'+d+'/contact','https://'+d+'/contact-us','https://'+d+'/about']
fetch([u for d in DOMS for u in sub[d]])
def has(t,e):
    t=t.lower().replace('%40','@').replace(' [at] ','@').replace('(at)','@').replace('[at]','@'); return e in t
R={}
for d,e in PAIRS:
    g=get('g|'+d+'|'+e) or []; pages=[home[d]]+sub[d]+gl[(d,e)]; P=[get('p|'+norm(u)) or {} for u in pages]
    R[d+'|'+e]=dict(google=len(g),snip=int(any(e in o['s'].lower() for o in g)),site=int(any(has(p.get('t',''),e) for p in P)),loaded=sum(p.get('ok',0) for p in P))
json.dump(R,open('web/onsite.json','w')); print('fails',dict(fails))
for t in W:
    es=[(d,e) for d in W[t] if d in DOMS for e in W[t][d]]; c=collections.Counter()
    for d,e in es:
        r=R[d+'|'+e]; c['n']+=1; c['on page we read']+=r['site']; c['google snippet shows it']+=r['snip']; c['either']+=int(r['site'] or r['snip']); c['google any result']+=int(r['google']>0); c['site did not load']+=int(r['loaded']==0)
    print(t,dict(c))
