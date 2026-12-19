# step 4: pick the 1,000 at random (fixed seed) from the checked pool. 400 local, 396 nationwide, 204 big.
import json,random,re,collections,os
from serp import many
from lib import *
P=json.load(open('checked.json')); random.seed(1000); random.shuffle(P)
LOC=('heating and air','dentists','law firms','property managers'); NAT=('finance','logistics','software','agencies','manufacturing','staffing')
SEC=json.load(open('second.json')) if os.path.exists('second.json') else {}
used=set();ul=set();un=set();out=[];short=[]
def ok(p):
    if SEC.get(p['d']) or (p['d']!=root(p['d']) and p['n'] not in LOC): return False
    c=p['c']
    if not c or not(c['fits'] and c['own_site'] and c['us']=='yes') or not c['name'].strip(): return False
    if p.get('moved') and root(p['moved'])!=root(p['d']): return False
    return root(p['d']) not in used and not(p.get('li') and slug(p['li']) in ul) and key(c['name']) not in un
def take(pool,k,group,niche,label):
    n=0
    for p in pool:
        if n>=k: break
        if not ok(p): continue
        used.add(root(p['d'])); un.add(key(p['c']['name']))
        if p.get('li'): ul.add(slug(p['li']))
        out.append(dict(group=group,niche=niche,name=p['c']['name'].strip(),domain=p['d'],size=label(p),source={'maps':'Google Maps','search':'Google Search','apollo':'Apollo'}[p['src']],linkedin=p.get('li') or '',hq=p.get('hq') or '',site_check=p['site'])); n+=1
    return n
for g in LOC:
    n=take([p for p in P if p['n']==g],100,'Local',g,lambda p:'')
    if n<100: short.append((g,n))
want={'1-10':(8,7),'11-50':(9,8),'51-200':(9,8),'201-1000':(9,8)}
for g in NAT:
    for z,w in want.items():
        S={s:[p for p in P if p['n']==g and p['src']==s and (p.get('size')==z or z=='1-10' and not p.get('size'))] for s in('maps','search')}
        lab=lambda p:p.get('size') or 'unknown'; got=0
        for s,k in zip(('maps','search'),w): got+=take(S[s],k,'Nationwide',g,lab)
        for s in('search','maps'):
            if got<sum(w): got+=take(S[s],sum(w)-got,'Nationwide',g,lab)
        if got<sum(w): short.append((g,z,got))
for g in NAT:   # a size band that ran short: fill the niche to 66 from its other bands
    have=sum(c['niche']==g for c in out)
    if have<66: take([p for p in P if p['n']==g and p.get('size') in(None,'1-10','11-50','51-200','201-1000')],66-have,'Nationwide',g,lambda p:p.get('size') or 'unknown')
for z in('1001-10000','10001+'):
    S={s:[p for p in P if p.get('size')==z and p['src']==s and (p['n']=='large' or s!='apollo')] for s in('apollo','search','maps')}
    got=0
    for s in S:
        n=take(S[s],34,'Large','large',lambda p:p['size']); got+=n
        if n<34: short.append(('large',z,s,n))
    for s in('search','maps','apollo'):
        if got<102: got+=take(S[s],102-got,'Large','large',lambda p:p['size'])
    if got<102: short.append(('large',z,'TOTAL',got))
Lc=[c for c in out if c['group']=='Local']
for c,r in zip(Lc,many([q(c['name'],c['domain']) for c in Lc],40)):
    x=read(r,c['domain'])
    if x and (x['w']==c['domain'] or namehit(c['name'],x['t'])): c.update(size=x['size'],linkedin=x['li'],hq=x['hq'])
    else: c['size']='unknown'
random.shuffle(out); json.dump(out,open('companies.json','w'),indent=0)
print(len(out),'short:',short)
for f in('group','source','site_check'): print(f,dict(collections.Counter(c[f] for c in out)))
print(sorted(collections.Counter((c['niche'],c['source']) for c in out).items()))
print(sorted(collections.Counter((c['group'],c['size']) for c in out).items()))
