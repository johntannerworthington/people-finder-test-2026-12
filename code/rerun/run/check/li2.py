# live LinkedIn profile for every person a tool gave a LinkedIn address for. One call per person, whoever found them.
import json,os,re,sys,threading,urllib.parse; sys.path.insert(0,'.'); import tools
from concurrent.futures import ThreadPoolExecutor
def slug(u):
    m=re.search(r'/in/([^/?#]+)',u or ''); s=urllib.parse.unquote(m.group(1)).strip() if m else ''; return s if re.match('AC[ow]A',s) else s.lower()   # member ids are case sensitive
F='check/li.jsonl'; D={}
if os.path.exists(F):
    for l in open(F): r=json.loads(l); D[r['k']]=r
def keep(e):
    if not e: return None
    f=lambda L:[{k:(x.get(k) if k!='endDate' else (x.get(k) or {}).get('text')) for k in('position','companyName','companyLinkedinUrl','companyUniversalName','duration','endDate')} for x in L or []]
    return dict(name=((e.get('firstName') or '')+' '+(e.get('lastName') or '')).strip(),headline=e.get('headline'),url=e.get('linkedinUrl'),loc=(e.get('location') or {}).get('linkedinText'),cur=f(e.get('currentPosition')),exp=f(e.get('experience')))
L=threading.Lock(); n=[0,0]
def one(k):
    s,j,h=tools.treg('harvest','harvestapi.linkedin.user.profile.main','GET',{'main':'true',('profileId' if re.match('AC[ow]A',k) else 'publicIdentifier'):k},'li1-'+re.sub('[^A-Za-z0-9-]','',k)+'-'+format(sum(map(ord,k)),'x')); c=int(h.get('X-Treg-Cost-Micro') or 0)
    r=dict(k=k,s=s,cost=c,found=bool((j or {}).get('element')),p=keep((j or {}).get('element')),e=None if (j or {}).get('element') else str(j)[:160])
    with L:
        open(F,'a').write(json.dumps(r)+'\n'); n[0]+=1; n[1]+=c
        if n[0]%500==0: print(n[0],'$%.2f'%(n[1]/1e6),flush=True)
        if s==402: tools.stop.set(); print('STOP',str(j)[:200])
if __name__=='__main__':
    K=sorted({slug(p['li']) for p in json.load(open('people.json'))}-{''}); T=[k for k in K if k not in D or D[k]['s']!=200]; print(len(K),'profiles',len(T),'to do',flush=True)
    with ThreadPoolExecutor(70) as e: list(e.map(one,T))
    print('END',dict(tools.RT),n[0],'$%.2f'%(n[1]/1e6))
