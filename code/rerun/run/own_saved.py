# emails each tool already gave with its people in the search (no new lookups). own/<tool>.json = {person id: email}
import json,sys,os,collections; sys.path[:0]=['.','check']
from score import R,C,ST,P,pid,rec
from people import raw
from persons import key
PX={pid(p):p for p in P}
def match(t,d,name):
    k=key(name or '')
    for q in (t,t+'~rank'):
        for i,_ in R[q].get(d,[]):
            if k in [tuple(x) for x in rec(t,i)['keys']]: return i
GET={'localpipe':lambda j:[(p.get('name'),p.get('email')) for p in j.get('people') or []],
'hunter':lambda j:[((p.get('first_name') or '')+' '+(p.get('last_name') or ''),p.get('value')) for p in (j.get('data') or {}).get('emails') or []],
'prospeo':lambda j:[(p['person'].get('full_name'),(p['person'].get('email') or {}).get('email')) for p in j.get('results') or []],
'getleads':lambda j:[(p.get('full_name'),p.get('work_email')) for p in j.get('contacts') or []],
'crawl4ai':lambda j:[((p.get('person') or p).get('name'),(p.get('email') or {}).get('value') if isinstance(p.get('email'),dict) else p.get('email')) for p in j.get('data') or []]}
for _t in('openmart','openmart_api'):
  if os.path.exists(f'out/{_t}.jsonl'): GET[_t]=lambda j:[((p.get('first_name') or '')+' '+(p.get('last_name') or ''),(p.get('email') or {}).get('email') if isinstance(p.get('email'),dict) else p.get('email')) for p in j.get('data') or []]   # Openmart's own API gives the email with the person
def pairs(t):
    if t=='listminer':
        for l in open('lm/owners.jsonl'):
            r=json.loads(l)
            for p in (r.get('r') or {}).get('results') or []:
                if p.get('full_name') and (p.get('email_type') or '').lower() not in('generic',): yield r['k'],p['full_name'],p.get('email')
        return
    for d,r in raw(t).items():
        for j in ((r['j'] if r['s']==200 else None),(r.get('j2') if r.get('s2')==200 else None)):
            if isinstance(j,dict):
                for name,e in GET[t](j): yield d,name,e
if __name__=='__main__':
    for t in list(GET)+['listminer']:
        O={}; star=0
        for d,name,e in pairs(t):
            if not e or '@' not in e: continue
            if '*' in e: star+=1; continue
            i=match(t,d,name)
            if i: O.setdefault(i,e.lower().strip())
        json.dump(O,open(f'own/{t}.json','w'))
        ppl=[(i,s) for L in R[t].values() for i,s in L]; rp=[i for i,s in ppl if s=='right']
        print(t.ljust(10),'people',len(ppl),'with own email',sum(i in O for i,_ in ppl),'| right',len(rp),'with own email',sum(i in O for i in rp),'| hidden emails',star)
