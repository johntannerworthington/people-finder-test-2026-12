# One poll per lookup that a tool accepted and has not answered yet. Sends no new lookup. Run from a run folder: python3 owed_poll.py forager
import json,sys,collections; sys.path[:0]=['.','check']
t=sys.argv[1]; sys.argv=['x','none','']
import own_find as m
last={}
for l in open(f'own/find_{t}.jsonl'): r=json.loads(l); last[r['k']]=r
owed=[r for r in last.values() if r.get('s')==202 and not r.get('fin') and r.get('asyn')]; c=collections.Counter()
for r in owed:
    a=json.loads(r['asyn']); sub=r.get('sub') or r['j']; i=m.dig(sub,a['id_from']); meth='POST' if a['poll']['param']['in']=='body' else 'GET'
    try: s2,j2,_h=m.req(t,meth,a['poll']['endpoint'],{a['poll']['param']['name']:i})
    except Exception as e: c['poll failed: '+type(e).__name__]+=1; continue
    st=m.dig(j2,a['status']['path']) if s2==200 else None; c[f'http {s2}, job status {st}']+=1
    if st in a['status']['success']+a['status']['failure']:
        r['sub']=sub; r['hold']=r.get('hold',r['cost']); r['j']=j2; r['s']=200; r['fin']=st; r['cost']=r['hold'] if m.mails(t,r) else 0
        open(f'own/find_{t}.jsonl','a').write(json.dumps(r)+'\n'); c['answered now'+(' with an email' if m.mails(t,r) else ', no email')]+=1
print(t,'owed',len(owed),dict(c))
