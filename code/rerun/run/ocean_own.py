# Ocean.io's own emails: its reveal only answers to a web address, so the answers land in own/ocean_hook.jsonl (ocean_hook.py behind a temporary tunnel)
# python3 ocean_own.py send <webhook base url> [n]   |   python3 ocean_own.py save
import json,sys,os,re,time; A=sys.argv[1:]; sys.argv=sys.argv[:1]+['plan','forager']; sys.path[:0]=['.','check']
import own_find as m
m.X['oceanio']=lambda j:[(p.get('name'),p.get('linkedinUrl'),p.get('id')) for p in j.get('people') or []]
SENT='own/ocean_sent.jsonl'; S={}
if os.path.exists(SENT):
    for l in open(SENT): r=json.loads(l); S.update({k:r for k in r['ks']})
def answers():   # ocean person id -> list of (email,status)
    O={}
    if os.path.exists('own/ocean_hook.jsonl'):
        for l in open('own/ocean_hook.jsonl'):
            try: j=json.loads(json.loads(l)['body'])
            except Exception: continue
            for p in (j.get('people') or j.get('data') or j.get('results') or ([j] if isinstance(j,dict) and j.get('id') else [])) if isinstance(j,dict) else j if isinstance(j,list) else []:
                if isinstance(p,dict) and p.get('id'): O[p['id']]=p
    return O
if A[0]=='send':
    BB=json.load(open('check/bb.json')); ANS=answers(); ID={}
    for k,r in S.items():   # make DONE from what came back, so todo() moves on to the next person where needed
        for i,pidn in zip(r['ks'],r['ids']):
            if i==k: ID[k]=pidn
    for k,i in ID.items():
        if i in ANS: m.DONE['oceanio'][k]=dict(k=k,d=k.split('|')[0],s=200,cost=0,j=ANS[i])
        else: m.DONE['oceanio'][k]=dict(k=k,d=k.split('|')[0],s=200,cost=0,j={},asyn='1')   # still waiting
    T=[m.info('oceanio',d,i) for d,i in m.todo('oceanio',BB)]; T=[p for p in T if p['id'] and p['k'] not in S][:int(A[2]) if len(A)>2 else None]; print('to send',len(T))
    for a in range(0,len(T),50):
        B=T[a:a+50]; s,j,h=m.req('oceanio','POST','oceanio.people.email.reveal',{'personIds':[p['id'] for p in B],'webhookUrl':A[1].rstrip('/')+'/ocean'},'own2-ocean-'+B[0]['id'])
        open(SENT,'a').write(json.dumps(dict(t=time.time(),s=s,cost=int(h.get('X-Treg-Cost-Micro') or 0),ks=[p['k'] for p in B],ids=[p['id'] for p in B],j=j))+'\n'); print(s,str(j)[:150],h.get('X-Treg-Cost-Micro')); time.sleep(1.2)
else:
    ANS=answers(); O={}; n=0
    for l in open(SENT):
        r=json.loads(l)
        for k,i in zip(r['ks'],r['ids']):
            n+=1; e=m.mails('oceanio',dict(s=200,j=ANS.get(i) or {},d=k.split('|')[0]))
            if e: O[k]=e[0]
    json.dump(O,open('own/oceanio.json','w')); print('sent',n,'answers',len(ANS),'emails',len(O),'cost $%.2f'%(sum(json.loads(l)['cost'] for l in open(SENT))/1e6))
