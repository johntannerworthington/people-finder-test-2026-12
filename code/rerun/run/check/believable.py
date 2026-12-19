# self-made "owners": anyone can write "Owner at <big company>" on LinkedIn. Compare top claims with what Google says about who runs the company
import json,os,re,sys,collections,urllib.request; sys.path[:0]=['.','check']; import batch
from concurrent.futures import ThreadPoolExecutor
C={c['domain']:c for c in json.load(open('companies.json'))}; J=[json.loads(l) for l in open('check/judge.jsonl')]; TI={}
for l in open('check/titles.jsonl'): r=json.loads(l); TI[r['id']]=r
def best(r):
    n=C[r['id'].split('|')[0]]['niche']; X=[(t,TI.get(n+'|'+re.sub(r'\s+',' ',t.strip().lower())[:160])) for t in r['titles'] if t and t.strip()]
    ok=[(t,q) for t,q in X if q and q['ok']=='yes']; return (ok or X or [(None,None)])[0],bool(ok),bool(ok) and all(q['top'] for _,q in ok)
G=collections.defaultdict(list)
for r in J:
    if r['works']!='yes': continue
    (t,q),ok,top=best(r)
    if ok and top: G[r['id'].split('|')[0]].append((r,t))
big=lambda c:c['group']=='Large' or c['size'] in('51-200','201-1000','1001-10000','10001+')
D={d:L for d,L in G.items() if big(C[d]) or len(L)>=4}
F='check/leaders.json'; LD=json.load(open(F)) if os.path.exists(F) else {}
def serper(d):
    c=C[d]; q=f'{c["name"]} {d} CEO president owner founder leadership team'
    rq=urllib.request.Request('https://google.serper.dev/search',data=json.dumps(dict(q=q,gl='us')).encode(),headers={'X-API-KEY':os.environ['SERPER_API_KEY'],'Content-Type':'application/json'})
    for a in range(4):
        try: j=json.load(urllib.request.urlopen(rq,timeout=40)); return d,([('Google box',json.dumps(j.get('knowledgeGraph') or j.get('answerBox'))[:500])] if j.get('knowledgeGraph') or j.get('answerBox') else [])+[(x.get('title'),x.get('snippet')) for x in j.get('organic') or []][:8]
        except Exception: __import__('time').sleep(2*(a+1))
    return d,None
SYS='''Anyone can write "Owner at <big company>" on LinkedIn, and many such profiles are junk. For each item you get a company, what Google says about who runs it, and LinkedIn people who claim to own, found or run the whole company. Say who is believable.
For each item give {"n":number,"fake":[numbers of the people who are NOT believable]}.
Not believable: an "owner", "business owner", "founder", "CEO" or "president" of a large or well-known company who does not match the people who really run it and has no supporting detail (empty profile, unrelated other jobs, a location far from the company, a personal-page name). At a company with hundreds of staff or with shareholders, a bare "Owner" is nearly always junk.
Believable: a name that Google confirms; a co-owner, partner or officer of a small or mid-size private firm with a normal work history; a CFO, COO or president of a unit with a normal career. When Google says nothing about a small private company, believe the profile. Use what you know about the company too.'''
if __name__=='__main__':
    T=[d for d in D if not LD.get(d)]
    with ThreadPoolExecutor(15) as e: LD.update(dict(e.map(serper,T)))
    json.dump(LD,open(F,'w')); I=[]
    for d,L in D.items():
        c=C[d]
        for k in range(0,len(L),25):
            X=L[k:k+25]; I.append((json.dumps([d]+[r['id'] for r,_ in X]),f"COMPANY: {c['name']} ({d}), {c['niche']}, staff {c['size']}\nGOOGLE:\n"+'\n'.join(f'- {a} | {b}' for a,b in LD.get(d) or [])+'\nPEOPLE:\n'+'\n'.join(f"{i+1}. {r['id'].split('|')[1]}: {t} | headline: {(r['head'] or [''])[0]} | jobs on profile: {r['npos']} | other current: {'; '.join(r['other'][:3])}" for i,(r,t) in enumerate(X))))
    print(len(D),'companies',len(I),'items',sum(map(len,D.values())),'people'); batch.run(I,SYS,'check/believable.jsonl','sonnet',size=8)
