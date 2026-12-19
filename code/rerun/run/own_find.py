# step 2, part 2: each tool's OWN email lookup for the right people it found. One person per company at a time:
# the next right person is looked up only when the earlier one got no working email. Raw answers: own/find_<tool>.jsonl
import json,os,sys,re,time,threading,urllib.request,urllib.error,urllib.parse,collections,random; sys.path[:0]=['.','check']
from concurrent.futures import ThreadPoolExecutor
from score import R,C,ST,P,pid,rec
from people import raw
from persons import key,toks,samef
PX={pid(p):p for p in P}; E=os.environ; CAP=float(E.get('CAP','60')); TOK=E['TREG_TOKEN']
j2=lambda *a:' '.join(x for x in a if x)
# what each tool returned for a person: (name, linkedin, the tool's own id)
X={'leadsforge':lambda j:[(j2(p.get('firstName'),p.get('lastName')),p.get('linkedinUrl') or '',p.get('id')) for p in j.get('leads') or []],
'dropleads':lambda j:[(p['fullName'],p.get('linkedinUrl'),p.get('id')) for p in (j.get('data') or {}).get('leads') or []],
'apollo':lambda j:[(j2(p.get('first_name'),p.get('last_name_obfuscated')),'',p.get('id')) for p in j.get('people') or []],
'datalegion':lambda j:[(m['person'].get('full_name'),m['person'].get('linkedin_url'),m['person'].get('legion_id')) for m in j.get('matches') or []],
'descovo':lambda j:[(p.get('name'),p.get('url'),None) for p in ((j.get('data') or {}).get('data') or [])],
'fiber':lambda j:[(p.get('name'),p.get('url'),None) for p in ((j.get('output') or {}).get('data') or [])],
'contactout':lambda j:[(p.get('full_name'),u,None) for u,p in (j.get('profiles').items() if isinstance(j.get('profiles'),dict) else [])],
'leadmagic':lambda j:[(p.get('full_name') or p.get('contact_full_name') or j2(p.get('contact_first_name') or p.get('first_name'),p.get('contact_last_name') or p.get('last_name')),p.get('contact_linkedin_url'),None) for p in j.get('people') or []],
'companyenrich':lambda j:[(p.get('name'),(p.get('socials') or {}).get('linkedin_url'),p.get('id')) for p in j.get('items') or []],
'lusha':lambda j:[(j2(p.get('firstName'),p.get('lastName')),'',p.get('id')) for p in j.get('results') or []],
'leadocean':lambda j:[(p['profile_data'].get('profile_full_name'),p['profile_data'].get('profile_url'),((p.get('meta') or {}).get('source_ids') or {}).get('person_id')) for p in j.get('data') or []],
'wiza':lambda j:[(p.get('full_name'),p.get('linkedin_url'),None) for p in j.get('profiles') or []],
'icypeas':lambda j:[(j2(p.get('firstname'),p.get('lastname')),p.get('profileUrl'),None) for p in j.get('leads') or []],
'prospeo':lambda j:[(p['person'].get('full_name'),p['person'].get('linkedin_url'),p['person'].get('person_id')) for p in j.get('results') or []]}
RAW={}; OLD=False   # OLD=True gives the record the lookups used before 2026-12-19, to find the people whose lookup must be made again
def info(t,d,i):
    p=rec(t,i) if not OLD else PX[i]; nm=max(p['names'],key=lambda z:(len(z.split())==2,len(z))) if p['names'] else ''; tk=[x for x in toks(nm) if len(x)>1]; li=''; xid=None
    if t in X:
        if t not in RAW: RAW[t]=raw(t)
        r=RAW[t].get(d); ks=[tuple(q) for q in p['keys']]
        for n,u,x in ([z for j in ((r['j'] if r['s']==200 else None),(r.get('j2') if r.get('s2')==200 else None)) if isinstance(j,dict) for z in X[t](j)] if r else []):
            if t=='apollo':
                w=(n or '').split(); f=toks(w[0])[0] if w and toks(w[0]) else ''; m=re.match(r"([^*]*)\*+(.*)",w[-1].lower()) if len(w)>1 else None
                hit=bool(m) and any(len(q)==2 and samef(q[0],f) and q[1].startswith(re.sub('[^a-z]','',m.group(1))) and q[1].endswith(re.sub('[^a-z]','',m.group(2))) for q in ks) or (p.get('hidden') and n in p['names'])
            else: hit=key(n or '') in ks
            if hit: li,xid=u or '',x; break
    if not li and p['li']: li='https://www.linkedin.com/in/'+p['li'][0]
    if li and not li.startswith('http'): li='https://'+li.lstrip('/')
    return dict(k=i,d=d,name=nm,first=tk[0] if tk else '',last=tk[-1] if len(tk)>1 else '',li=li,id=xid,w=toks(nm))
W={'getWorkEmails':True,'getPersonalEmails':False,'getPhoneNumbers':False}
# id, method, body, threads, what it needs
T={'leadocean':('leadocean.people.email.find.work','GET',lambda p:{'linkedin_url':p['li']},6,'li'),
'datalegion':('datalegion.people.email.find.work','POST',lambda p:{'legion_id':p['id']} if p['id'] else {'social_url':p['li']} if p['li'] else {'full_name':p['name'],'company':p['d']},5,''),
'dropleads':('dropleads.people.email.find','POST',lambda p:{'first_name':p['first'],'last_name':p['last'],'company_domain':p['d']},10,'last'),
'leadsforge':('leadsforge.people.email.find','POST',lambda p:{'personID':p['id']} if p['id'] else {'firstName':p['first'],'lastName':p['last'],'companyDomain':p['d']},10,''),
'leadmagic':('leadmagic.people.email.find','POST',lambda p:{'full_name':p['name'],'domain':p['d']},8,'last'),
'prospeo':('prospeo.people.enrich','POST',lambda p:{'only_verified_email':False,'enrich_mobile':False,'only_verified_mobile':False,'data':{'person_id':p['id']} if p['id'] else {'linkedin_url':p['li']}},6,''),
'apollo':('apollo.people.bulk_enrich','POST',lambda p:{'details':[{'id':p['id']}]},5,'id'),
'icypeas':('icypeas.people.email.find','POST',lambda p:{'firstname':p['first'],'lastname':p['last'],'domainOrCompany':p['d']},8,'last'),
'wiza':('wiza.people.email.find','POST',lambda p:{'individual_reveal':{'profile_url':p['li']},'enrichment_level':'partial','email_options':{'accept_work':True,'accept_personal':False,'accept_generic':False}},5,'li'),
'descovo':('descovo.people.email.find','POST',lambda p:{'linkedinUrl':p['li'],'enrichmentType':W},10,'li'),
'fiber':('fiber-ai.people.contacts.reveal','POST',lambda p:{'linkedinUrl':p['li'],'enrichmentType':W,'validateEmails':True},10,'li'),
'contactout':('contactout.people.contact.work','GET',lambda p:{'profile':p['li'],'email_type':'work'},5,'li'),
'lusha':('lusha.people.contacts.enrich','POST',lambda p:{'ids':[p['id']],'reveal':['emails']},4,'id'),
'companyenrich':('companyenrich.people.email','GET',lambda p:{'id':p['id'],'domain':p['d']},5,'id'),
'crustdata':('crustdata.people.enrich','POST',lambda p:{'professional_network_profile_urls':[p['li']],'fields':['business_email']},4,'li'),
'forager':('forager.people.email.find','POST',lambda p:{'first_name':p['first'],'last_name':p['last'],'domain':p['d']},20,'last')}
NEED={t:T[t][4] for t in T}; CANT=collections.defaultdict(set)   # what each tool's email lookup needs from its own answer; the people it therefore cannot look up
# 2026-12-19: a second lookup of the same tool, for the people its main lookup cannot be made for from the tool's own answer
# (it gave an initial for the last name, or no profile link). Each person still gets one lookup. (when to use it, id, method, body)
slug_=lambda u:re.sub(r'[/?#].*','',u.split('/in/')[-1]) if '/in/' in (u or '') else ''
ALT={'leadocean':(lambda p:bool(p['id']) and (not p['li'] or p['k'] in REDOK.get('leadocean',())),'leadocean.people.email.find.work','GET',lambda p:{'person_id':p['id']}),   # its own person id; also for the people whose link it answered "no profile for this key"
'leadmagic':(lambda p:not p['last'] and bool(p['li']),'leadmagic.b2b-profile-email','POST',lambda p:{'profile_url':p['li']}),
'dropleads':(lambda p:not p['last'] and bool(p['id']),'dropleads.people.enrich','POST',lambda p:{'id':p['id']}),
'forager':(lambda p:not p['last'] and bool(slug_(p['li'])),'forager.people.email.find','POST',lambda p:{'linkedin_public_identifier':slug_(p['li'])}),
'icypeas':(lambda p:not p['last'] and bool(p['w']),'icypeas.people.email.find','POST',lambda p:{'firstname':p['w'][0],'lastname':p['w'][-1] if len(p['w'])>1 else '','domainOrCompany':p['d']})}
alt=lambda t,p:t in ALT and ALT[t][0](p)
can=lambda t,p:alt(t,p) or not NEED.get(t) or bool(p[NEED[t]])
MAXC={'descovo':'0.05'}   # never the turbo price
EM=re.compile(r'^[^@\s*]+@[^@\s*]+\.[a-z]{2,}$',re.I)
def mails(t,r):   # the work emails in one answer, best first
    j=r.get('j'); o=[]
    if r.get('s') not in(200,201) or not isinstance(j,(dict,list)): return o
    if isinstance(j,dict) and 'outputProvider' in j: e=j.get('output') if j.get('status')=='accepted' else None; return [e.strip().lower()] if isinstance(e,str) and EM.match(e.strip()) else []   # Clay's waterfall: only the email it accepted
    def walk(x,path=''):
        if isinstance(x,dict):
            ty=str(x.get('type') or x.get('email_type') or x.get('emailType') or '').lower()
            if ty in('personal','generic','private'): return
            for k,v in x.items(): walk(v,path+'.'+k.lower())
        elif isinstance(x,list):
            for v in x: walk(v,path)
        elif isinstance(x,str) and 'mail' in path and 'personal' not in path and EM.match(x.strip()): o.append(x.strip().lower())
    walk(j); o=list(dict.fromkeys(o)); d=r.get('d') or ''
    return sorted(o,key=lambda e:not e.endswith('@'+d))
lock=threading.Lock(); DONE=collections.defaultdict(dict); stop=threading.Event(); RT=collections.Counter()
for t in T:
    f=f'own/find_{t}.jsonl'
    if os.path.exists(f):
        for l in open(f): r=json.loads(l); DONE[t][r['k']]=r
spent=sum(r['cost'] for t in DONE for r in DONE[t].values())/1e6; start=spent
# 2026-12-19: lookups that were made with another record's spelling, link or id for the person (see score.rec) are made again with the tool's own.
# redo_plan.json lists them: {tool: [[company, person id], ...]}. The old answer is set aside until the new one (marked redo) is saved.
REDO={t:{tuple(x) for x in v} for t,v in json.load(open('redo_plan.json')).items()} if os.path.exists('redo_plan.json') else {}
REDOK={t:{i for _,i in v} for t,v in REDO.items()}
def apply_redo(t):
    for i in REDOK.get(t,()):
        if i in DONE[t] and not DONE[t][i].get('redo'): del DONE[t][i]
for t in T: apply_redo(t)
IDEM=lambda r:r.get('s')==422 and 'Idempotency-Key' in str(r.get('j'))   # the key was used before with a different request (the other search, or the other record): not an answer, ask again under a new key
def req(t,m,eid,b,key=None):
    u='https://treg.to/call/'+eid; d=None; h={'X-Treg-Token':TOK,'Accept':'application/json','User-Agent':'python'}
    if t in MAXC: h['X-Treg-Route-Max-Cost']=MAXC[t]
    if key: h['Idempotency-Key']=key
    if m=='GET': u+='?'+urllib.parse.urlencode(b)
    else: d=json.dumps(b).encode(); h['Content-Type']='application/json'
    try: r=urllib.request.urlopen(urllib.request.Request(u,method=m,data=d,headers=h),timeout=200); s=r.status
    except urllib.error.HTTPError as e: r=e; s=e.code
    x=r.read()
    try: j=json.loads(x)
    except Exception: j={'raw':x[:300].decode('utf8','replace')}
    return s,j,r.headers
def one(t,p):
    global spent
    if stop.is_set(): return
    eid,m,b,_,_=T[t]; rd=p['k'] in REDOK.get(t,()); al=alt(t,p)
    if al: _,eid,m,b=ALT[t]
    k0=None; k='own%s-%s-%s'%('3' if rd else '2',t,re.sub('[^a-z0-9.-]','-',p['k'].lower())); cost=0
    for a in range(8):
        if stop.is_set(): return
        try: s,j,h=req(t,m,eid,b(p),k)
        except Exception as e: s,j,h=0,{'exc':type(e).__name__},{}
        if s==422 and 'Idempotency-Key' in str(j) and not k.startswith('own4-'): k='own4-'+k.split('-',1)[1]; RT[t,'new key']+=1; continue
        if s in(429,503,502,504,524,409,0,500): RT[t,s]+=1; time.sleep(min(60,float(h.get('Retry-After') or 0) or 2*1.7**a)+random.random()); continue
        break
    cost=int(h.get('X-Treg-Cost-Micro') or 0)
    r=dict(k=p['k'],d=p['d'],s=s,cost=cost,call=h.get('X-Treg-Call-Id'),state=h.get('X-Treg-Result-State'),asyn=h.get('X-Treg-Async'),j=j)
    if rd: r['redo']=True
    if al: r['alt']=eid
    if r['asyn'] and s in(200,201,202): poll(t,r)
    with lock:
        DONE[t][p['k']]=r; open(f'own/find_{t}.jsonl','a').write(json.dumps(r)+'\n'); spent+=cost/1e6
        if s==402 or spent-start>CAP: stop.set(); print('STOP',t,s,round(spent-start,2),str(j)[:200],flush=True)
def dig(o,path):
    for k in path.split('.'):
        o=(o[int(k)] if isinstance(o,list) and k.isdigit() and int(k)<len(o) else o.get(k) if isinstance(o,dict) else None)
    return o
def poll(t,r):   # a lookup that answers later: ask for its result until it is finished. The hold is charged only when an email came back.
    a=json.loads(r['asyn']); sub=r.get('sub') or r['j']; i=dig(sub,a['id_from']); r['sub']=sub; r['hold']=r.get('hold',r['cost']); m='POST' if a['poll']['param']['in']=='body' else 'GET'
    for _ in range(240):
        try: s2,j2,_h=req(t,m,a['poll']['endpoint'],{a['poll']['param']['name']:i})
        except Exception: s2,j2=0,{}
        st=dig(j2,a['status']['path']) if s2==200 else None
        if st in a['status']['success']+a['status']['failure']: r['j']=j2; r['s']=200; r['fin']=st; r['cost']=r['hold'] if mails(t,r) else 0; return
        time.sleep(max(3,a.get('interval',3)))
    r['fin']=None
OKS=('right','not believable')   # decided 2026-12-17: a person LinkedIn shows in the job counts when the email works
def todo(t,BB):   # per company: the next right person, unless an earlier one already has a working email or is waiting for its check
    good=lambda e:BB.get(e,{}).get('r') in('deliverable','risky'); out=[]
    for d,L in [x for q in (t,t+'~rank') for x in R[q].items()]:
        if any(good(m[0]) for i,s in L if s in OKS and (q:=DONE[t].get(i)) and (m:=mails(t,q))): continue   # company already reached
        for i,s in L:
            if s not in OKS: continue
            r=DONE[t].get(i)
            if r is None or r['s'] in(0,402,429,500,502,503,504,524,409) or IDEM(r):
                if not can(t,info(t,d,i)): CANT[t].add(i); continue   # this lookup cannot be made for this person, so the next right person at the company gets the turn (2026-12-19: before, such a person blocked the company)
                (d,i) in out or out.append((d,i)); break
            if r.get('asyn') and not r.get('fin'): break   # still waiting for its answer
            em=mails(t,r)
            if em and (good(em[0]) or em[0] not in BB): break
    return out
def collect(t): return {i:m[0] for i,r in DONE[t].items() if (m:=mails(t,r))}
if __name__=='__main__':
    mode=sys.argv[1]; tools=sys.argv[2].split(','); n=int(sys.argv[3]) if len(sys.argv)>3 else None
    BB=json.load(open('check/bb.json'))
    if mode=='save':
        for t in tools: O=collect(t); json.dump(O,open(f'own/{t}.json','w')); print(t,'looked up',len(DONE[t]),'emails',len(O),dict(collections.Counter(r['s'] for r in DONE[t].values())),'$%.2f'%(sum(r['cost'] for r in DONE[t].values())/1e6))
        sys.exit()
    def run(t):
        for r in [r for r in DONE[t].values() if r.get('asyn') and not r.get('fin') and r['s'] in(200,201,202)]:   # answers still owed from an earlier run
            poll(t,r)
            with lock: open(f'own/find_{t}.jsonl','a').write(json.dumps(r)+'\n')
        S=[info(t,d,i) for d,i in todo(t,BB)]; need=T[t][4]; S=[p for p in S if can(t,p)][:n]
        print(t,'to look up',len(S),'| cannot be looked up (missing %s):'%need if CANT[t] else '',len(CANT[t]) if CANT[t] else '',flush=True)
        if mode=='plan': return
        with ThreadPoolExecutor(T[t][3]) as e: list(e.map(lambda p:one(t,p),S))
        D=[DONE[t][p['k']] for p in S if p['k'] in DONE[t]]; print(t,'done',len(D),dict(collections.Counter(r['s'] for r in D)),'emails',sum(bool(mails(t,r)) for r in D),'$%.2f'%(sum(r['cost'] for r in D)/1e6),flush=True)
    th=[threading.Thread(target=run,args=(t,)) for t in tools]; [x.start() for x in th]; [x.join() for x in th]
    print('END spent this run $%.2f'%(spent-start),dict(RT))
