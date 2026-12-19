# step 2 in Clay: Openmart, Surfe and Clay's own work email finder, each on its own right people. One run per person.
import json,subprocess,os,sys,time,re,collections,concurrent.futures as cf
X=os.path.dirname(os.path.abspath(__file__))+'/'; os.chdir(X+'..'); sys.path[:0]=['.','check']
import own_find as m
C=os.path.expanduser('~/.local/bin/clay'); W=json.load(open(X+'wf_own.json')); OK={W[t]['w'] for t in W}
def sh(*a): r=subprocess.run([C,*a],capture_output=True,text=True); return r.returncode,r.stdout,r.stderr
def start(t,p):
    w=W[t]['w']; assert w in OK
    for i in range(5):
        rc,o,e=sh('workflows','runs','test',w,'--inputs',json.dumps(dict(domain=p['d'],name=m.C[p['d']]['name'],full_name=p['name'],linkedin=p['li'] or '')))
        if rc==0:
            try: return json.loads(o).get('runId')
            except Exception: return None
        if 'approval_required' in e:
            q=re.search(r'aar_[A-Za-z0-9]+',e)
            rc,o,e=sh('approvals','approve',q.group(0),'--always-allow')
            if rc==0:
                try: return json.loads(o)['result']['body']['workflowRun']['id']
                except Exception: return None
        time.sleep(4*(i+1))
    print('ERR start',t,e[:300],flush=True)
def get(t,p,rid):
    rc,o,e=sh('workflows','runs','get',rid,'--verbose')
    if rc: return None
    j=json.loads(o)
    if j.get('status') not in('completed','failed'): return None
    N=j['nodes']; N=N.values() if isinstance(N,dict) else N
    out=next(((x.get('output') or x.get('outputs') or {}) for x in N if (x.get('name') or x.get('nodeName'))==t),{})
    return dict(k=p['k'],d=p['d'],redo=p['k'] in m.REDOK.get(t,()),s=200 if j['status']=='completed' else 500,cost=0,run=rid,credits=(j.get('dataCreditsUsed') or 0),actions=(j.get('actionCreditsUsed') or 0),j=out.get('result') if isinstance(out,dict) and 'result' in out else out)
def load(t):
    f=f'own/find_{t}.jsonl'
    if os.path.exists(f):
        for l in open(f): r=json.loads(l); m.DONE[t][r['k']]=r
    m.apply_redo(t)
rk=lambda t,p:t+'|'+p['k']+('|redo' if p['k'] in m.REDOK.get(t,()) else '')   # a lookup made again gets its own run
m.NEED.update(surfe='name',openmart='name',clay='name')
bal=lambda:json.loads(sh('credits','balance')[1])['balance']
if __name__=='__main__':
    mode,tools=sys.argv[1],sys.argv[2].split(','); n=int(sys.argv[3]) if len(sys.argv)>3 else None; cap=float(os.environ.get('CCAP','3000')); BB=json.load(open('check/bb.json'))
    for t in tools: load(t)
    if mode=='save':
        tools=[t for t in tools if not (t=='openmart' and os.path.exists('out/openmart.jsonl'))]   # Openmart's emails come from its own API here (own_saved.py), not from Clay lookups
        for t in tools: O=m.collect(t); json.dump(O,open(f'own/{t}.json','w')); print(t,'looked up',len(m.DONE[t]),'emails',len(O),'credits',round(sum(r.get('credits',0) for r in m.DONE[t].values()),1),'actions',sum(r.get('actions',0) for r in m.DONE[t].values()))
        sys.exit()
    b0=bal(); print('balance',b0,flush=True)
    for t in tools:
        S=[m.info(t,d,i) for d,i in m.todo(t,BB)]; S=[p for p in S if p['name']][:n]; print(t,'to look up',len(S),flush=True)
        if mode=='plan': continue
        RF=X+'own_runs.json'; R=json.load(open(RF)) if os.path.exists(RF) else {}; i=0; open_={}
        for p in S:
            if rk(t,p) in R and not (p['k'] in m.DONE[t] and m.DONE[t][p['k']]['s']==500): open_[p['k']]=p   # a failed run gets a new run
        S=[p for p in S if p['k'] not in open_]
        with cf.ThreadPoolExecutor(8) as ex:
            while i<len(S) or open_:
                k=max(0,min(48-len(open_),len(S)-i)); B=S[i:i+k]; i+=k
                for p,rid in zip(B,ex.map(lambda p:start(t,p),B)):
                    if rid: R[rk(t,p)]=rid; open_[p['k']]=p
                json.dump(R,open(RF,'w')); time.sleep(6)
                L=list(open_.values())
                for p,r in zip(L,ex.map(lambda p:get(t,p,R[rk(t,p)]),L)):
                    if r: m.DONE[t][p['k']]=r; open(f'own/find_{t}.jsonl','a').write(json.dumps(r)+'\n'); del open_[p['k']]
                if i%240==0 or not open_:
                    sp=b0-bal(); print(t,i,'started',len(open_),'open, credits spent',round(sp,1),flush=True)
                    if sp>cap: print('STOP at credit limit'); sys.exit()
        D=[m.DONE[t][p['k']] for p in S if p['k'] in m.DONE[t]]; print(t,'done',len(D),dict(collections.Counter(r['s'] for r in D)),'emails',sum(bool(m.mails(t,r)) for r in D),flush=True)
