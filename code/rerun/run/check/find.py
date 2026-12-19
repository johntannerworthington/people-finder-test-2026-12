# people with no working LinkedIn address from any tool: look them up by name + company (LinkedIn search), and read what Google has (Serper)
import json,os,re,sys,threading,urllib.request; sys.path[:0]=['.','check']; import tools; from li2 import slug
from persons import key,samef,toks
from concurrent.futures import ThreadPoolExecutor
C={c['domain']:c for c in json.load(open('companies.json'))}; LI={}
for l in open('check/li.jsonl'):
    r=json.loads(l)
    if r['found'] or r['k'] not in LI: LI[r['k']]=r
P=[p for p in json.load(open('persons.json')) if not any(LI.get(k,{}).get('found') for k in p['li'])]
pid=lambda p:p['domain']+'|'+re.sub('[^a-z* ]','',p['names'][0].lower())
F='check/find.jsonl'; D={}
if os.path.exists(F):
    for l in open(F): r=json.loads(l); D[r['id']]=r
L=threading.Lock(); n=[0,0]
def serper(q):
    rq=urllib.request.Request('https://google.serper.dev/search',data=json.dumps(dict(q=q,gl='us')).encode(),headers={'X-API-KEY':os.environ['SERPER_API_KEY'],'Content-Type':'application/json'})
    for a in range(4):
        try: return [dict(t=x.get('title'),u=x.get('link'),s=x.get('snippet')) for x in json.load(urllib.request.urlopen(rq,timeout=40)).get('organic') or []][:8]
        except Exception as e: err=e; __import__('time').sleep(2*(a+1))
    return None
def hit(p,e):
    if p.get('hidden'):
        t=p['names'][0].split(); m=re.match(r"([^*]*)\*+(.*)",t[-1].lower()); k=key(e.get('name') or '')
        return bool(m and len(k)==2 and samef(k[0],(toks(t[0]) or [''])[0]) and k[1].startswith(re.sub('[^a-z]','',m.group(1))) and k[1].endswith(re.sub('[^a-z]','',m.group(2))))
    a,b=key(p['names'][0]),key(e.get('name') or ''); return len(a)==2 and len(b)==2 and a[1]==b[1] and samef(a[0],b[0])
def one(p):
    c=C[p['domain']]; i=pid(p); nm=p['names'][0]; cost=0; S=[]
    qs=[{'search':nm.split()[0],'keywordsCompany':c['name']},{'search':nm.split()[0]+' '+c['name']}] if p.get('hidden') else [{'search':nm,'keywordsCompany':c['name']},{'search':nm+' '+c['name']}]
    for a,q in enumerate(qs):
        s,j,h=tools.treg('hs','harvestapi.linkedin.profile.search','GET',{**q,'page':1},f'hs2-{a}-'+re.sub('[^a-z0-9]','_',i)); cost+=int(h.get('X-Treg-Cost-Micro') or 0)
        S+=[(e.get('publicIdentifier'),e.get('name'),e.get('position')) for e in (j or {}).get('elements') or [] if e.get('publicIdentifier') and hit(p,e)]
        if S: break
    g=[] if p.get('hidden') else serper(f'"{nm}" {c["name"]}'); w=[] if p.get('hidden') else serper(f'site:{p["domain"]} "{nm}"')
    r=dict(id=i,li=list({x[0]:x for x in S}.values())[:3],google=g,site=w,cost=cost)
    with L:
        open(F,'a').write(json.dumps(r)+'\n'); n[0]+=1; n[1]+=cost
        if n[0]%300==0: print(n[0],'$%.2f'%(n[1]/1e6),flush=True)
if __name__=='__main__':
    T=[p for p in P if pid(p) not in D or D[pid(p)]['google'] is None]; print(len(P),'people',len(T),'to do',flush=True)
    with ThreadPoolExecutor(25) as e: list(e.map(one,T))
    R=[json.loads(l) for l in open(F)]; print('END $%.2f'%(n[1]/1e6),'found on LinkedIn',sum(bool(r['li']) for r in R),'on own site',sum(bool(r['site']) for r in R),'of',len(R))
