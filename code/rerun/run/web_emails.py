# the separate table: emails found on the company's website (info@, office@ ...) from the tools that offer them
# Hunter (generic emails of a domain) and Icypeas (role emails) are asked here; ListMiner's are in lm/web.jsonl, QuickEnrich's came with its search
import json,os,sys,re,threading; sys.argv=sys.argv[:1]+['plan','forager']+sys.argv[1:]; sys.path[:0]=['.','check']
import own_find as m
from concurrent.futures import ThreadPoolExecutor
C=json.load(open('companies.json')); L=threading.Lock()
T={'hunter':('hunter.companies.emails','GET',lambda d:{'domain':d,'type':'generic','limit':10}),
   'icypeas':('icypeas.companies.emails.role','POST',lambda d:{'domainOrCompany':d})}
def run(t,n=None):
    f=f'web/{t}.jsonl'; D={json.loads(l)['k'] for l in open(f)} if os.path.exists(f) else set(); S=[c['domain'] for c in C if c['domain'] not in D][:n]
    def one(d):
        eid,me,b=T[t]; s,j,h=m.req(t,me,eid,b(d),'web2-%s-%s'%(t,d)); r=dict(k=d,d=d,s=s,cost=int(h.get('X-Treg-Cost-Micro') or 0),asyn=h.get('X-Treg-Async'),j=j)
        if r['asyn'] and s in(200,201,202): m.poll(t,r)
        with L: open(f,'a').write(json.dumps(r)+'\n')
    with ThreadPoolExecutor(6) as e: list(e.map(one,S))
    R=[json.loads(l) for l in open(f)]; print(t,len(R),'$%.2f'%(sum(r['cost'] for r in R)/1e6),sum(bool(mails(t,r)) for r in R))
EM=re.compile(r'[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}',re.I)
def mails(t,r): return sorted(set(x.lower() for x in EM.findall(json.dumps(r.get('j'))) if '*' not in x))
if __name__=='__main__':
    for t in sys.argv[3].split(','): run(t,int(sys.argv[4]) if len(sys.argv)>4 else None)
