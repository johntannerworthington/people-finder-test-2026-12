# A LocalPipe LinkedIn link counts as evidence only when the live profile's name is the person's name.
# (LocalPipe's links pointed at a different person 28% of the time; no other tool was above 1.1%.)
# Rebuilds persons.json from people.json with those links dropped, keeping the ids people already had.
import json,re,collections,os
BEFORE=os.environ.get('BEFORE','localpipe')   # the tool that is being added now; ids people had before it are kept
from persons import key,samef,toks,slug,build
LI={}
for l in open('check/li.jsonl'): r=json.loads(l); LI[r['k']]=r
def match(n,pn):
    a=[x for x in toks(n) if len(x)>1]; b=[x for x in toks(pn) if len(x)>1]
    if not a or not b: return True
    if len(a)==1 or len(b)==1: return any(samef(x,y) for x in a for y in b)
    f,l=a[0],a[-1]
    if '*' in l: return samef(f,b[0]) and b[-1].startswith(l.replace('*',''))
    return (l in b or b[-1] in a) and (any(samef(f,y) for y in b[:-1]) or any(samef(b[0],x) for x in a[:-1]) or (len(f)==1 and b[0][0]==f))
if __name__=='__main__':
    R=json.load(open('people.json')); n=collections.Counter()
    for r in R:
        p=LI.get(slug(r['li'])) if r['li'] else None
        if r['tool'].startswith('localpipe') and p and p.get('found') and not match(r['name'],p['p']['name']): r['li']=''; n[r['tool'].split('~')[0]]+=1   # only LocalPipe: the others were already checked and are at 1% or less
    print('links dropped',sum(n.values()),n.most_common(6))
    P,h=build(R); nid=lambda d,x:d+'|'+re.sub('[^a-z* ]','',x.lower()); pid=lambda p:nid(p['domain'],p['names'][0])
    A={pid(p) for p in json.load(open('persons.before-%s.json'%BEFORE))}; fix=0
    for p in P:
        if pid(p) in A: continue
        old=[x for x in p['names'] if nid(p['domain'],x) in A]
        if old: p['names'].remove(old[0]); p['names'].insert(0,old[0]); fix+=1
    B={pid(p) for p in P}; json.dump(P,open('persons.json','w')); print(len(P),'people | ids kept by reordering',fix,'| old ids gone',len(A-B),'| new',len(B-A))
