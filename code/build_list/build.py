# step 2: one pool of candidates. Drops every domain we had used before, reads staff size from LinkedIn (through Google), checks the homepage loads.
import json,re,random,collections,difflib,ssl,urllib.request,urllib.error,concurrent.futures as cf,html
from lib import *
from serp import many
SEEN={root(d) for d in json.load(open('seen_before.json'))}
LOC=('heating and air','dentists','law firms','property managers')
P=[];drop=collections.Counter()
def add(**k):
    d=k['d']
    if not d or '.' not in d or BAD.search(d) or re.match(r'(careers|jobs|local|locations|blog|docs|support|news|stores?|apps?|shop|go|info)\.',d): return
    if root(d) in SEEN: drop[k['src'],'used before']+=1; return
    P.append(k)
L={}
G=json.load(open('gather.json')); go=lambda u:'google.com/goto' in (u or '')
for k in range(4):   # Maps often gives a Google redirect in place of the website: ask Serper where it leads
    bad=sorted({p['website'] for t,r in G if t[0]=='maps' for p in r.get('places') or [] if go(p.get('website'))}); print('redirects',len(bad),flush=True)
    if not bad: break
    ch=[bad[i:i+20] for i in range(0,len(bad),20)]
    if k:
        for c in ch: c.append(f'https://example.com/{k}')
    M={}
    for c,r in zip(ch,many([('resolve',{'urls':c}) for c in ch],8)):
        for x,y in zip(c,r.get('urls') or []): M[x]=y if isinstance(y,str) else (y or {}).get('url')
    for t,r in G:
        for p in r.get('places') or []:
            if go(p.get('website')) and M.get(p['website']): p['website']=M[p['website']]
for t,r in G:
    if t[0]=='maps':
        for p in r.get('places') or []:
            w=p.get('website') or ''
            if 'google.com/' in w: continue
            add(src='maps',n=t[1],size=None,d=dom(w),name=p['title'],li=None)
    elif t[0]=='search_org':
        for o in r.get('organic') or []:
            if re.match(r'(the |\W)*(top|best|\d+)\b',o['title'],re.I): continue
            parts=re.split(r'\s[|\-–—]\s|: ',o['title']); st=re.sub('[^a-z0-9]','',dom(o['link']).rsplit('.',1)[0])
            nm=max(parts,key=lambda x:difflib.SequenceMatcher(None,re.sub('[^a-z0-9]','',x.lower()),st).ratio()) if len(parts)>1 else parts[0]
            add(src='search',n=t[1],size=None,d=dom(o['link']),name=o.get('siteName') or nm,li=None)
    else:
        for o in r.get('organic') or []:
            if slug(o['link']): L.setdefault(slug(o['link']),(t[1],o['title'].split(' | ')[0].split(' - LinkedIn')[0].split(': ')[0]))
for a in json.load(open('apollo.json')): add(**a)
LS=sorted(L); random.Random(5).shuffle(LS); c=collections.Counter(); print('linkedin pages',len(LS),flush=True)
W=[]
for s,r in zip(LS,many([('search',{'q':f'site:linkedin.com/company/{s} "Company size"','gl':'us'}) for s in LS],40)):
    x=read(r,sl=s); c['sized']+=bool(x)
    if not x or not x['us']: continue
    d=x['w']
    if not d or d.count('.')<1 or len(d.split('.')[-1])<2: W.append(dict(src='search',n=L[s][0],size=x['size'],d='',name=L[s][1],li=x['li'],hq=x['hq'])); continue
    add(src='search',n=L[s][0],size=x['size'],d=d,name=L[s][1],li=x['li'],hq=x['hq']); c['good']+=1
random.Random(6).shuffle(W); W=[p for p in W if p['n']=='large'][:300]+[p for p in W if p['n']!='large'][:300]
for p,r in zip(W,many([('search',{'q':f"{p['name']} official website",'gl':'us'}) for p in W],40)):
    k=key(p['name'])
    for o in (r.get('organic') or [])[:5]:
        d=re.sub(r'^(ir|careers|jobs|about|corporate|investors?)\.','',dom(o['link'])); st=key(d.rsplit('.',1)[0])
        if BAD.search(d) or not st: continue
        if st in k or k in st or difflib.SequenceMatcher(None,st,k).ratio()>.7: p['d']=d; add(**p); c['website found']+=1; break
print(c,dict(drop),flush=True)
seen={}; random.Random(17).shuffle(P)
for p in sorted(P,key=lambda p:p['src']!='apollo' and not p.get('size')): seen.setdefault(root(p['d']) if p['n'] not in LOC else p['d'],p)   # one row per company; a row with a size wins
U=list(seen.values()); random.Random(21).shuffle(U)
by=collections.defaultdict(list)
for p in U: by[p['n'],p['src'],bool(p['size'])].append(p)
A=[];OK=[]
for (n,s,z),v in sorted(by.items()):
    if n in LOC: OK+=v[:230]
    elif s=='apollo' or (not z and n=='large'): A+=v
    elif not z: A+=v[:300]
    else: OK+=v[:140 if n!='large' else 400]
print('size lookups',len(A),flush=True)
for p,r in zip(A,many([q(p['name'],p['d']) for p in A],40)):
    x=read(r,p['d']); p['why']='no page'
    if x:
        st=key(p['d'].rsplit('.',1)[0])
        if x['w']==p['d'] or namehit(p['name'],x['t']) or (len(st)>4 and (st in key(x['t']) or key(x['t']) in st and len(key(x['t']))>4)):
            p.update(size=x['size'] if p['src']!='apollo' else p['size'],lisize=x['size'],li=x['li'],hq=x['hq'],lname=x['t'],why='ok')
        else: p['why']='other company'
    if p['n']=='large' and p['src']=='maps' and p.get('size') not in('1001-10000','10001+'): continue   # Maps "headquarters" results: keep only the big ones
    OK.append(p)
print(collections.Counter((p['src'],p['why']) for p in A),flush=True)
ctx=ssl._create_unverified_context(); UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36'}
def page(p):
    for u in('https://'+p['d'],'https://www.'+p['d'],'http://'+p['d']):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=15,context=ctx); t=r.read(600000).decode('utf8','ignore'); p['final']=dom(r.url)
            ti=re.search(r'<title[^>]*>(.*?)</title>',t,re.S|re.I); b=re.sub(r'<(script|style|noscript|svg)\b.*?</\1>',' ',t,flags=re.S|re.I); b=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',b)))
            p['site']='ok'; p['title']=html.unescape(ti.group(1)).strip()[:200] if ti else ''; p['text']=b[:1800]+(' ... '+b[-700:] if len(b)>2500 else ''); return
        except urllib.error.HTTPError as e: p['site']=f'http {e.code}'
        except Exception as e: p['site']='dead '+type(e).__name__
with cf.ThreadPoolExecutor(80) as ex: list(ex.map(page,OK))
print(len(OK),collections.Counter(p['site'] for p in OK).most_common(8))
json.dump(OK,open('cand.json','w'))
for k,v in sorted(collections.Counter((p['n'],p['src'],p['size'] or '?') for p in OK).items()): print(*k,v)
