# Openmart on its own API key (find_people): the people it names for our job titles, with the emails it gives for them.
# One task per company: title = our title list for the company's niche written as one phrase, max_k = 3 (the same 3-person cap as every tool), EMAIL only.
#   python3 om_api.py pilot N     -> om_api/pilot.jsonl      (N random companies, to measure credits and compare with the Clay route)
#   python3 om_api.py all         -> om_api/people.jsonl     (every company not done yet)
# A batch whose submit answer is unknown is never sent again: its companies stay out until someone looks (om_api/batches.jsonl).
import json,os,sys,time,random,urllib.request,urllib.error; sys.path[:0]=['.']
import people as pp
K=os.environ['OPENMART_API_KEY']; B='https://api.openmart.ai/api/v1/task'
def H(m,u,b=None,base=B,tries=6):
    r=urllib.request.Request(base+u,method=m,data=json.dumps(b).encode() if b is not None else None,headers={'Authorization':'Bearer '+K,'Accept':'application/json','Content-Type':'application/json','User-Agent':'python'})
    for a in range(tries):
        try: x=urllib.request.urlopen(r,timeout=150); return x.status,json.load(x)
        except urllib.error.HTTPError as e:
            if e.code in(429,500,502,503,504) and m=='GET': time.sleep(5*(a+1)); continue
            return e.code,{'err':e.read()[:300].decode('utf8','replace')}
        except Exception as e:
            if m!='GET': return 0,{'err':type(e).__name__}   # a submit that got no answer is not repeated
            time.sleep(5*(a+1))
    return 0,{}
balance=lambda:H('GET','/credit-balance',base='https://api.openmart.ai/api/v2')[1].get('balance')
def phrase(T): T=list(dict.fromkeys(T)); return T[0] if len(T)==1 else ', '.join(T[:-1])+' or '+T[-1]
def title(c): return phrase(pp.TT[c['niche']][:10])
if __name__=='__main__':
    mode=sys.argv[1]; os.makedirs('om_api',exist_ok=True); F='om_api/'+('pilot' if mode=='pilot' else 'people')+'.jsonl'; BF='om_api/batches.jsonl'
    C=json.load(open('companies.json')); D={json.loads(l)['k'] for l in open(F)} if os.path.exists(F) else set()
    OPEN=[json.loads(l) for l in open(BF)] if os.path.exists(BF) else []; OPEN=[b for b in OPEN if b['f']==F]; sent={d for b in OPEN for d in b['ks']}
    T=[c for c in C if c['domain'] not in D and c['domain'] not in sent]
    if mode=='pilot': T=random.Random(7).sample(T,int(sys.argv[2])) if not D and not sent else []
    if mode=='collect': T=[]   # send nothing: only download the answers of batches already sent
    if mode=='plan': print('companies to send',len(T),'| balance',balance(),'| example title:',title(T[0]) if T else ''); sys.exit()
    b0=balance(); print('balance before',b0,'| to send',len(T),flush=True)
    if mode=='budget':   # rounds sized to the credits left, in random order, so whatever is done when the credits end is a random sample of the companies
        random.Random(11).shuffle(T); rate=float(sys.argv[2]) if len(sys.argv)>2 else 4.35; i=0
        while i<len(T):
            bal=balance()
            if not isinstance(bal,(int,float)): print('STOP: no balance answer'); break
            n=min(len(T)-i,300,int((bal-30)/(rate*1.3)))
            if n<15: print('STOP: balance',bal,'| credits per company so far',round(rate,2),'| companies not sent',len(T)-i,flush=True); break
            V=T[i:i+n]; i+=n; got=[]
            for q in range(0,len(V),100):
                W=V[q:q+100]; s,j=H('POST','/batch/find_people',[dict(domain=c['domain'],company_name=c['name'],title=title(c),max_k=3,country='US',info_access=['EMAIL'],tracking_id=c['domain']) for c in W])
                if s not in(200,201,202) or 'batch_id' not in j: print('STOP',s,str(j)[:300],flush=True); i=len(T); break
                x=dict(id=j['batch_id'],ks=[c['domain'] for c in W],t=time.time(),f=F); open(BF,'a').write(json.dumps(x)+'\n'); got.append(x)
            for x in got:
                for _ in range(240):
                    s,j=H('GET',f"/batch/{x['id']}/status"); st=j.get('status') if isinstance(j.get('status'),dict) else j
                    if st.get('batch_ready'): break
                    time.sleep(10)
                ids=[]
                for q in('COMPLETED','ERRORED','FAILED'):
                    s,j=H('GET',f"/batch/{x['id']}/task_ids?status={q}"); L=j if isinstance(j,list) else j.get('task_ids') or j.get('data') or []
                    ids+=[(y if isinstance(y,str) else y.get('task_id') or y.get('id')) for y in L]
                for t in dict.fromkeys(ids):
                    s,j=H('GET','/'+t); k=j.get('tracking_id')
                    if k and k not in D: open(F,'a').write(json.dumps(dict(k=k,s=s,j=j))+'\n'); D.add(k)
            b2=balance(); done=sum(len(x['ks']) for x in got)
            if isinstance(b2,(int,float)) and done: rate=max(1.0,(bal-b2)/done)
            print('round: sent',done,'| saved so far',len(D),'| balance',bal,'->',b2,'| credits per company this round',round(rate,2),flush=True)
        T=[]; OPEN=[]
    for i in range(0,len(T),100):
        V=T[i:i+100]; s,j=H('POST','/batch/find_people',[dict(domain=c['domain'],company_name=c['name'],title=title(c),max_k=3,country='US',info_access=['EMAIL'],tracking_id=c['domain']) for c in V])
        if s not in(200,201,202) or 'batch_id' not in j: print('STOP',s,str(j)[:300]); break
        b=dict(id=j['batch_id'],ks=[c['domain'] for c in V],t=time.time(),f=F); open(BF,'a').write(json.dumps(b)+'\n'); OPEN.append(b); print('sent',len(V),flush=True)
    for b in OPEN:
        if all(k in D for k in b['ks']): continue
        for _ in range(180):
            s,j=H('GET',f"/batch/{b['id']}/status"); st=j.get('status') if isinstance(j.get('status'),dict) else j
            if st.get('batch_ready'): break
            time.sleep(10)
        ids=[]
        for q in('COMPLETED','ERRORED','FAILED'):
            s,j=H('GET',f"/batch/{b['id']}/task_ids?status={q}"); L=j if isinstance(j,list) else j.get('task_ids') or j.get('data') or []
            ids+=[(x if isinstance(x,str) else x.get('task_id') or x.get('id')) for x in L]
        n=0
        for t in dict.fromkeys(ids):
            s,j=H('GET','/'+t); k=j.get('tracking_id')
            if k and k not in D: open(F,'a').write(json.dumps(dict(k=k,s=s,j=j))+'\n'); D.add(k); n+=1
        print('batch',b['id'][:8],{x:st.get(x) for x in('completed','errored','total','batch_ready')},'saved',n,flush=True)
    R=[json.loads(l) for l in open(F)] if os.path.exists(F) else []; P=[len(r['j'].get('data') or []) for r in R]; E=[sum(1 for p in (r['j'].get('data') or []) if isinstance(p.get('email'),dict) and p['email'].get('email')) for r in R]
    b1=balance(); print(len(R),'companies | with people',sum(x>0 for x in P),'| people',sum(P),'| emails',sum(E),'| balance after',b1,'| credits used this run',(b0-b1) if isinstance(b0,int) and isinstance(b1,int) else '?')
