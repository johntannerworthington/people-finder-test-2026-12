# Deep check for the company emails the first pass did not find: crawl the company's own site (raw HTML, sitemap, scripts),
# and look for the email as text, in a mailto link, HTML-encoded, or hidden by Cloudflare's email protection.
# python web_deep.py [N sites] [max pages per site] -> web/deep.json (private: holds emails). Needs httpx.
import asyncio,json,re,sys,html,urllib.parse,collections,httpx,time,warnings
warnings.filterwarnings('ignore')
import os as _o
DT=_o.environ.get('DEEP_TOOL'); DF=DF if not DT else 'web/deep_'+DT.lower()+'.json'
W=json.load(open('web/emails_by_tool.json')); W={t:v for t,v in W.items() if not DT or t==DT}; R=json.load(open('web/onsite.json'))
NS=int(sys.argv[1]) if len(sys.argv)>1 else 10**9; MAXP=int(sys.argv[2]) if len(sys.argv)>2 else 250
T=collections.defaultdict(set)
for t in W:
    for d in W[t]:
        for e in W[t][d]:
            if not (R[d+'|'+e]['site'] or R[d+'|'+e]['snip']): T[d].add(e)
try: OUT=json.load(open(DF))
except Exception: OUT={}
DOMS=[d for d in sorted(T) if d not in OUT][:NS]
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36','Accept':'text/html,application/xhtml+xml,*/*;q=0.8','Accept-Language':'en-US,en;q=0.9'}
CF=re.compile(r'(?:data-cfemail="|email-protection#)([0-9a-f]{6,})',re.I)
def cf(h):
    try: k=int(h[:2],16); return ''.join(chr(int(h[i:i+2],16)^k) for i in range(2,len(h),2)).lower()
    except Exception: return ''
def forms(raw):
    t=raw.lower(); u=html.unescape(t); q=urllib.parse.unquote(u)
    q2=re.sub(r' ?[\[\(] ?at ?[\]\)] ?','@',q); q2=re.sub(r' ?[\[\(] ?dot ?[\]\)] ?','.',q2)
    return (t,u,q,q2,q.replace('\\u0040','@')),{cf(m) for m in CF.findall(raw)}
PRI=re.compile(r'contact|about|team|staff|people|location|leadership|our-|meet|directory|office|branch|agent|attorney|doctor|provider|careers|support|privacy|terms|legal',re.I)
SKIP=re.compile(r'\.(pdf|jpe?g|png|gif|svg|webp|zip|mp4|mp3|css|ico|woff2?|ttf|xml|docx?|xlsx?|js)(\?|$)',re.I)
sem=asyncio.Semaphore(300)
async def get(c,u):
    async with sem:
        try:
            r=await c.get(u,timeout=20)
            if r.status_code!=200: return r.status_code,'',str(r.url)
            return 200,r.text[:1_500_000],str(r.url)
        except Exception: return 0,'',u
async def site(c,d):
    root=d.lower().replace('www.',''); want=set(T[d]); found={}; seen=set(); q=[]; st=collections.Counter(); js=[]
    def same(u):
        h=urllib.parse.urlsplit(u).hostname or ''; return h==root or h.endswith('.'+root)
    def push(u):
        u=u.split('#')[0]
        if u.startswith('http') and same(u) and u not in seen and not SKIP.search(u):
            seen.add(u); (q.insert(0,u) if PRI.search(urllib.parse.urlsplit(u).path) else q.append(u))
    def scan(u,raw,how):
        fs,cfs=forms(raw)
        for e in list(want-set(found)):
            if e in cfs: found[e]=dict(url=u,how='hidden by Cloudflare')
            elif e in fs[0]: found[e]=dict(url=u,how=how)
            elif any(e in f for f in fs[1:]): found[e]=dict(url=u,how=how+', encoded')
    def links(u,t):
        for h in re.findall(r'href\s*=\s*["\']([^"\'#>]+)',t):
            try: push(urllib.parse.urljoin(u,html.unescape(h)))
            except Exception: pass
        for h in re.findall(r'<script[^>]+src\s*=\s*["\']([^"\']+)',t):
            try: v=urllib.parse.urljoin(u,h)
            except Exception: continue
            if same(v) and v not in seen and len(js)<25: seen.add(v); js.append(v)
    base=None
    for u in ('https://'+d+'/','https://www.'+root+'/','http://'+d+'/'):
        s,t,fu=await get(c,u)
        if s==200: base=fu; break
        st[s]+=1
    if not base: return d,dict(ok=0,status={str(k):v for k,v in st.items()},found={},pages=0)
    seen.add(base); pages=1; t1=time.time(); await asyncio.to_thread(lambda:(scan(base,t,'page'),links(base,t)))
    sm=[urllib.parse.urljoin(base,p) for p in('/sitemap.xml','/sitemap_index.xml','/wp-sitemap.xml')]; done=0; locs=[]
    while sm and done<8:
        s,x,_=await get(c,sm.pop(0)); done+=1
        if s==200:
            for l in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>',x):
                l=html.unescape(l).replace('<![CDATA[','').replace(']]>',''); (sm.append(l) if l.endswith('.xml') else locs.append(l))
    for l in locs[:3000]: push(l)
    while q and pages<MAXP and len(found)<len(want) and time.time()-t1<300:
        b=[q.pop(0) for _ in range(min(8,len(q),MAXP-pages))]; pages+=len(b)
        for (s,t,fu),u in zip(await asyncio.gather(*(get(c,u) for u in b)),b):
            st[s]+=1
            if s==200: await asyncio.to_thread(lambda u=u,t=t:(scan(u,t,'page'),links(u,t)))
    if len(found)<len(want) and js:
        for (s,t,fu),u in zip(await asyncio.gather(*(get(c,u) for u in js)),js):
            if s==200: await asyncio.to_thread(scan,u,t,'script')
    return d,dict(ok=1,status={str(k):v for k,v in st.items()},found=found,pages=pages,left=len(q))
async def main():
    t0=time.time(); n=0
    async with httpx.AsyncClient(headers=UA,follow_redirects=True,verify=False,limits=httpx.Limits(max_connections=350)) as c:
        gate=asyncio.Semaphore(90)
        async def one(d):
            async with gate:
                try: return await asyncio.wait_for(site(c,d),900)
                except Exception as e: return d,dict(ok=0,status={'err':type(e).__name__},found={},pages=0)
        for f in asyncio.as_completed([one(d) for d in DOMS]):
            d,r=await f; OUT[d]=r; n+=1
            if n%25==0: json.dump(OUT,open(DF,'w')); print(n,len(DOMS),int(time.time()-t0),flush=True)
    json.dump(OUT,open(DF,'w'))
asyncio.run(main())
c=collections.Counter(); how=collections.Counter()
for d in OUT:
    c['sites']+=1; c['site loaded']+=OUT[d]['ok']; c['emails wanted']+=len(T[d]); c['emails found']+=len(OUT[d]['found']); c['pages']+=OUT[d]['pages']
    for e,v in OUT[d]['found'].items(): how[v['how']]+=1
print(dict(c),dict(how))
for t in W:
    es=[(d,e) for d in W[t] if d in OUT for e in W[t][d] if e in T[d]]; print(t,'unfound before',len(es),'now found',sum(e in OUT[d]['found'] for d,e in es))
