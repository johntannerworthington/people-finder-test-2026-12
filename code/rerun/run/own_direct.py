# step 2 for the three tools on their own keys: QuickEnrich, Blitz, AI Ark. Same rule: one right person per company at a time.
import json,os,sys,collections,threading; sys.path[:0]=['.','check']
import direct_tools as D
import own_find as m
from concurrent.futures import ThreadPoolExecutor
m.X['aiark']=lambda j:[(p['profile'].get('full_name'),(p.get('link') or {}).get('linkedin'),p.get('id')) for p in j.get('content') or []]
m.X['blitz']=lambda j:[(p['person'].get('full_name'),p['person'].get('linkedin_url'),None) for p in j.get('results') or []]
CALL={'quickenrich':lambda p:D.quickenrich(dict(first=p['first'],last=p['last'],domain=p['d']))[0] if p['last'] else None,
'blitz':lambda p:(D.RT['blitz'].wait(),D.call('POST',D.Bz+'/v2/enrichment/email',D.BH,dict(person_linkedin_url=p['li'])))[1] if p['li'] else None,
'aiark':lambda p:D.arkx(dict(id=p['id'])) if p['id'] else None}
m.NEED.update(quickenrich='last',blitz='li',aiark='id')
L=threading.Lock()
for t in CALL:
    f=f'own/find_{t}.jsonl'
    if os.path.exists(f):
        for l in open(f): r=json.loads(l); m.DONE[t][r['k']]=r
    m.apply_redo(t)
def one(t,p):
    x=CALL[t](p)
    if x is None: return
    s,j=x; r=dict(k=p['k'],d=p['d'],s=s,cost=0,j=j)
    if p['k'] in m.REDOK.get(t,()): r['redo']=True
    if s in(401,402,403): print(t,'STOP',s,str(j)[:200],flush=True); os._exit(1)
    with L: m.DONE[t][p['k']]=r; open(f'own/find_{t}.jsonl','a').write(json.dumps(r)+'\n')
if __name__=='__main__':
    mode,tools=sys.argv[1],sys.argv[2].split(','); n=int(sys.argv[3]) if len(sys.argv)>3 else None; BB=json.load(open('check/bb.json'))
    if mode=='bal': print({k:(s,str(j)[:160]) for k,(s,j) in D.balances().items()}); sys.exit()
    for t in tools:
        if mode=='save': O=m.collect(t); json.dump(O,open(f'own/{t}.json','w')); print(t,'looked up',len(m.DONE[t]),'emails',len(O),dict(collections.Counter(r['s'] for r in m.DONE[t].values()))); continue
        S=[m.info(t,d,i) for d,i in m.todo(t,BB)][:n]; print(t,'to look up',len(S),flush=True)
        if mode=='plan': continue
        with ThreadPoolExecutor(4) as e: list(e.map(lambda p:one(t,p),S))
        R=[m.DONE[t][p['k']] for p in S if p['k'] in m.DONE[t]]; print(t,'done',len(R),dict(collections.Counter(r['s'] for r in R)),'emails',sum(bool(m.mails(t,r)) for r in R),flush=True)
