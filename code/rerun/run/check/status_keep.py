# A tool added after every other tool had been checked (LocalPipe, then Openmart's own API). A person who already had a verdict keeps it,
# so adding a tool later cannot move anyone else's score. Only people nobody had named before get a new verdict.
import json,os,re,sys; sys.path[:0]=['.','check']
from judge import pid
BEFORE=os.environ.get('BEFORE','localpipe')   # which earlier state to keep: check/status.before-<BEFORE>.json and persons.before-<BEFORE>.json
old=json.load(open('check/status.before-%s.json'%BEFORE)); new=json.load(open('check/status.json'))
json.dump(new,open('check/status.with-%s-raw.json'%BEFORE,'w')); n=sum(1 for i in new if i in old and new[i]!=old[i])
for i in new:
    if i in old: new[i]=old[i]
# Two earlier records can turn out to be one person once a new row links them. The merged record keeps one of the two ids.
# If that id had no verdict ("unconfirmed") and the id that disappeared had one, the person keeps the verdict it had (2026-12-19).
m=0; f='persons.before-%s.json'%BEFORE
if os.path.exists(f):
    P=json.load(open('persons.json')); nid=lambda d,x:d+'|'+re.sub('[^a-z* ]','',x.lower()); gone={pid(p) for p in json.load(open(f))}-{pid(p) for p in P}
    for p in P:
        k=pid(p)
        if (new.get(k) or {}).get('s','unconfirmed')!='unconfirmed': continue
        best=next((old[i] for i in (nid(p['domain'],x) for x in p['names']) if i in gone and i in old and old[i].get('s','unconfirmed')!='unconfirmed'),None)
        if best: new[k]=best; m+=1
json.dump(new,open('check/status.json','w')); print('kept earlier verdict for',n,'people; new people',sum(i not in old for i in new),'| merged people who kept the verdict of the record that disappeared',m)
