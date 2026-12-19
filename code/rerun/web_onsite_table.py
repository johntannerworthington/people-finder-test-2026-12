# Were the company emails really on the company's website? Reads the private check (web/onsite.json, made by web_onsite.py) and writes counts only.
# Run from the owners run folder: python3 ../../../code/rerun/web_onsite_table.py -> data/rerun/website-emails-on-site.csv
import json,os,csv
W=json.load(open('web/emails_by_tool.json')); R=json.load(open('web/onsite.json')); B=json.load(open('check/bb.json'))
ok=lambda e:(B.get(e) or {}).get('r') in('deliverable','risky'); D=json.load(open('web/deep.json'))
import os
if os.path.exists('web/deep_localpipe.json'):
    for d,r in json.load(open('web/deep_localpipe.json')).items(): D.setdefault(d,{'found':{}})['found'].update(r['found'])   # second pass: a crawl of the company's own site for the emails the first pass missed (web_deep.py)
on=lambda d,e:bool(R[d+'|'+e]['site'] or R[d+'|'+e]['snip'] or e in (D.get(d) or {}).get('found',{}))
import math
rows=[]; HIT={}
for t in W:
    es=[(d,e) for d in W[t] for e in W[t][d]]; f=sum(on(d,e) for d,e in es)
    HIT[t]={d for d in W[t] if any(on(d,e) and ok(e) for e in W[t][d])}; co=len(HIT[t])   # the companies where this tool gave a working email that is on the website
    rows.append([t,len(es),f,round(100*f/len(es),1),co,round(co/10,1)])
rows.sort(key=lambda r:-r[4])
for r in rows:   # is the gap to the first tool beyond luck? the same companies, exact two-sided sign test on the ones only one of the two got
    x=len(HIT[rows[0][0]]-HIT[r[0]]); y=len(HIT[r[0]]-HIT[rows[0][0]]); n=x+y
    r.append('' if r is rows[0] else round(1.0 if not n else min(1.0,2*sum(math.comb(n,i) for i in range(min(x,y)+1))/2**n),3))
with open('../../../data/rerun/website-emails-on-site.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['tool','emails returned','emails we found on the website','percent','companies with a working email we found on the website','percent of 1000','chance the gap to the first tool is luck']); w.writerows(rows)
for r in rows: print(r)
