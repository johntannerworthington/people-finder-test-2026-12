# Findymail's own email finder (name + website) for the right people Findymail named
import json,sys,os; sys.path[:0]=['.','check']
from score import R,P,pid,rec
import emails as m
from concurrent.futures import ThreadPoolExecutor
TOOL=sys.argv[1] if len(sys.argv)>1 else 'findymail'   # 'clay' (2026-12-19): Clay people search gets Findymail only, the first step of Clay's own email waterfall
I={i for q in(TOOL,TOOL+'~rank') for L in R[q].values() for i,s in L if s in('right','not believable')}
best=lambda p:max(p['names'],key=lambda z:(len(z.split())==2,len(z)))
# 2026-12-19: the name is the one in the tool's own record (score.rec). People first looked up under another record's spelling (redo_findymail.json) are looked up again and kept under "<tool>::<id>".
REDO=set(json.load(open('redo_findymail.json')).get(TOOL,[])) if os.path.exists('redo_findymail.json') else set()
fid=lambda i:TOOL+'::'+i if i in REDO else i
T=[(fid(i),best(rec(TOOL,i)),rec(TOOL,i)['domain']) for i in I if fid(i) not in m.D]
print(len(I),'people',len(T),'to do',m.credits(),flush=True)
with ThreadPoolExecutor(40) as e: list(e.map(m.find,T))
D={}
for l in open(m.F): r=json.loads(l); D[r['id']]=r
O={i:D[fid(i)]['email'] for i in I if D.get(fid(i),{}).get('email')}; json.dump(O,open(f'own/{TOOL}.json','w')); print('emails',len(O),m.credits())
