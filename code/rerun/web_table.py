# The separate table: emails a tool found on the company's own website (info@, office@, or a person's address printed on the site).
# Run from the owners run folder: python3 ../../../code/rerun/web_table.py   -> data/rerun/website-emails.csv (no emails in it)
import json,os,sys,csv,re,collections; sys.path[:0]=['.','check']
from score import C
import people as pp
from emails import bb
EM=re.compile(r'^[^@\s*]+@[^@\s*]+\.[a-z]{2,}$',re.I); W=collections.defaultdict(lambda:collections.defaultdict(set))
def add(t,d,e):
    if isinstance(e,str) and EM.match(e.strip()) and d in C: W[t][d].add(e.strip().lower())
for l in open('lm/web.jsonl'):
    r=json.loads(l)
    for p in (r.get('r') or {}).get('results') or []: add('ListMiner',r['k'],p.get('email'))
for l in open('web/hunter.jsonl'):
    r=json.loads(l)
    for p in ((r.get('j') or {}).get('data') or {}).get('emails') or [] if isinstance(r.get('j'),dict) else []: add('Hunter',r['k'],p.get('value'))
for l in open('web/icypeas.jsonl'):
    r=json.loads(l)
    for it in (r.get('j') or {}).get('items') or [] if isinstance(r.get('j'),dict) else []:
        for p in (it.get('results') or {}).get('emails') or []: add('Icypeas',r['k'],p.get('email'))
import os as _os
if _os.path.exists('web/openmart.jsonl'):
    for l in open('web/openmart.jsonl'):
        r=json.loads(l)
        for p in (r.get('j') or {}).get('data') or []: add('Openmart',r['k'],p.get('email') if isinstance(p,dict) else None)
for d,r in pp.raw('localpipe').items(): add('LocalPipe',d,(r.get('j') or {}).get('business_email'))
for d,r in pp.raw('quickenrich').items():
    for j in (r.get('j'),r.get('j2')):
        x=j.get('data') if isinstance(j,dict) else None
        for p in (x if isinstance(x,list) else [x] if isinstance(x,dict) else []): add('QuickEnrich',d,p.get('home_page_email'))
json.dump({t:{d:sorted(W[t][d]) for d in W[t]} for t in W},open('web/emails_by_tool.json','w'))   # private: holds emails
B=bb({e for t in W for d in W[t] for e in W[t][d]}); ok=lambda e:B.get(e,{}).get('r') in('deliverable','risky')
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','data','rerun'); P={}
for r in csv.DictReader(open(os.path.join(OUT,'owners-results-by-company.csv'))):
    if r['reached']=='1': P.setdefault(r['tool'],set()).add(r['company website'])
rows=[]
for t in W:
    any_={d for d in W[t]}; good={d for d in W[t] if any(ok(e) for e in W[t][d])}; both=good|P.get(t,set()); em=[e for d in W[t] for e in W[t][d] if e in B]
    rows.append([t,len(C),len(any_),len(good),round(100*len(good)/len(C),1),len(P.get(t,set())),len(both),round(100*len(both)/len(C),1),round(100*sum(B[e]['r']=='undeliverable' for e in em)/max(1,len(em)),1)])
rows.sort(key=lambda r:-r[6])
with open(os.path.join(OUT,'website-emails.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['tool','companies searched','companies with a website email','companies with a working website email','percent','reached with a right person (main score)','any working email, person or website','percent','percent of its website emails that bounce']); w.writerows(rows)
for r in rows: print(r)

# What kind of address each tool gave: a shared inbox (info@, office@ ...) on the company's domain, another address on its domain, or an address somewhere else.
GEN=re.compile(r'^(info|sales|office|contact|hello|support|admin|service|help|team|mail|inquir|enquir|customerservice|cs|care|booking|appointments?|frontdesk|reception|marketing|hr|jobs|careers|billing|accounts?|orders?|general|press|media|hi|hey|welcome|estimat|quotes?|scheduling|dispatch|parts|rentals?|leasing|events?|reservations?|membership|store|shop|web|online|staff|manager|owner|ask|questions?)')
with open(os.path.join(OUT,'website-email-kinds.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['tool','emails returned',"shared inbox on the company's domain","other address on the company's domain",'address on another domain'])
    for r in rows:
        t=r[0]; k=collections.Counter()
        for d in W[t]:
            for e in W[t][d]:
                l,dm=e.rsplit('@',1); k['x' if not dm.endswith(d.lower().replace('www.','')) else 'g' if GEN.match(l) else 'o']+=1
        w.writerow([t,sum(k.values()),k['g'],k['o'],k['x']]); print(t,dict(k))
