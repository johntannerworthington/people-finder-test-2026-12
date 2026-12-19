# final label for each unique person: right | wrong title | left | wrong company | not believable | unconfirmed
import json,re,sys,collections; sys.path[:0]=['.','check']
from believable import C,J,TI,best
FK=set()
try:
    for l in open('check/believable.jsonl'):
        r=json.loads(l); k=json.loads(r['id'])
        for i in r.get('fake') or []:
            if isinstance(i,int) and 0<i<len(k): FK.add(k[i])
except FileNotFoundError: pass
ST={}
for r in J:
    if r['works']=='unclear': s='unconfirmed'; t=None
    elif r['works'] in('left','never'): s={'left':'left','never':'wrong company'}[r['works']]; t=None
    else:
        (t,q),ok,top=best(r)
        s='right' if ok and r['id'] not in FK else 'not believable' if ok else 'wrong title' if t else 'unconfirmed'
    ST[r['id']]=dict(s=s,title=t,src=r['src'])
if __name__=='__main__': json.dump(ST,open('check/status.json','w')); print(collections.Counter(v['s'] for v in ST.values())); print(collections.Counter((v['src'],v['s']) for v in ST.values()))
