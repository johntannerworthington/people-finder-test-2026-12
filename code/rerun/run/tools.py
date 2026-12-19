# Every tool: same companies, same titles (titles.py), up to 3 people. The website search first; when it gives fewer than 3 people and the tool can search by company name, one more search by name (answer kept as j2). Raw answers in out/<tool>.jsonl
import json,os,sys,time,threading,urllib.request,urllib.error,urllib.parse,collections,random
from concurrent.futures import ThreadPoolExecutor
from titles import T as TT,EXC
E=os.environ; CAP=float(E.get('CAP','90'))
ti=lambda c:TT[c['niche']][:10]; ex=lambda c:EXC[c['niche']]
term=lambda L:[{'type':'term','term':x} for x in L]
jb=lambda c:{'currentCompanies':[{'domain':c['domain']}],'searchParams':{'jobTitleV2':{'anyOf':term(ti(c)),'noneOf':term(ex(c))}},'pageSize':3}
crust=lambda c:{'limit':3,'filters':{'op':'and','conditions':[{'field':'experience.employment_details.current.company_website_domain','type':'=','value':c['domain']},{'op':'or','conditions':[{'field':'experience.employment_details.current.title','type':'[.]','value':x} for x in ti(c)]}]+[{'field':'experience.employment_details.current.title','type':'(!)','value':x} for x in ex(c)]}}
sq=lambda s:s.replace("'","''").lower()
dl=lambda c:{'limit':3,'sql':"SELECT * FROM people WHERE company_domain = '%s' AND (%s) AND %s"%(sq(c['domain']),' OR '.join(f"job_title LIKE '%{sq(x)}%'" for x in ti(c)),' AND '.join(f"job_title NOT LIKE '%{sq(x)}%'" for x in ex(c)))}
# tool: (treg id, method, body, threads)
G={'leadsforge':('leadsforge.people.search','POST',lambda c:{'companyDomains':{'include':[c['domain']]},'leadJobTitles':{'include':ti(c),'exclude':ex(c)},'limit':3},5),
'dropleads':('dropleads.people.search','POST',lambda c:{'filters':{'companyDomains':[c['domain']],'jobTitles':ti(c),'jobTitlesExclude':ex(c)},'pagination':{'page':1,'limit':3}},8),
'apollo':('apollo.people.search','POST',lambda c:{'q_organization_domains_list':[c['domain']],'person_titles':ti(c),'per_page':10},8),
'crawl4ai':('crawl4ai.people.search','POST',lambda c:{'where':{'company':{'domain':c['domain']},'person':{'title':ti(c)}},'limit':10},10),
'hunter':('hunter.companies.emails','GET',lambda c:{'domain':c['domain'],'job_titles':','.join(ti(c)),'type':'personal','limit':10},8),
'crustdata':('crustdata.people.search','POST',crust,6),
'datalegion':('datalegion.people.search.base','POST',dl,5),
'oceanio':('oceanio.people.search','POST',lambda c:{'size':3,'companiesFilters':{'includeDomains':[c['domain']]},'peopleFilters':{'jobTitleKeywords':{'anyOf':ti(c),'noneOf':ex(c)}}},6),
'findymail':('findymail.search.employees','POST',lambda c:{'website':c['domain'],'job_titles':ti(c),'count':3},8),
'descovo':('descovo.people.search','POST',jb,8),'fiber':('fiber-ai.people.search','POST',jb,8),
'contactout':('contactout.people.search','POST',lambda c:{'domain':[c['domain']],'job_title':ti(c),'exclude_job_titles':ex(c),'current_titles_only':True,'page_size':3,'reveal_info':False},5),
'leadmagic':('leadmagic.people.search','POST',lambda c:{'company_domain':c['domain'],'titles':ti(c),'limit':10,'include_contact_details':False},5),
'companyenrich':('companyenrich.people.search','POST',lambda c:{'pageSize':3,'filter':{'domain':[c['domain']],'position':ti(c)}},5),
'lusha':('lusha.people.search','POST',lambda c:{'pagination':{'page':0,'size':10},'filters':{'companies':{'include':{'domains':[c['domain']]}},'contacts':{'include':{'jobTitles':ti(c)},'exclude':{'jobTitles':ex(c)}}}},4),
'_pdl_left_out':('pdl.people.search','GET',lambda c:{'sql':"SELECT * FROM person WHERE job_company_website='%s' AND (%s)"%(sq(c['domain']),' OR '.join(f"job_title LIKE '%{sq(x)}%'" for x in ti(c)))+''.join(f" AND job_title NOT LIKE '%{sq(x)}%'" for x in ex(c)),'size':3},4),
'icypeas':('icypeas.people.search','POST',lambda c:{'query':{'currentCompanyWebsite':{'include':[c['domain']]},'currentJobTitle':{'include':ti(c),'exclude':ex(c)}},'pagination':{'size':3}},8)}
G['prospeo']=('prospeo.people.search','POST',lambda c:{'page':1,'filters':{'company':{'websites':{'include':[c['domain']]}},'person_job_title':{'include':ti(c),'exclude':ex(c),'match_mode':'CONTAINS'}}},4)
FEW=()
del G['_pdl_left_out']
nm=lambda c:c['name']
crustn=lambda c:{'limit':3,'filters':{'op':'and','conditions':[{'field':'experience.employment_details.current.name','type':'=','value':nm(c)},{'op':'or','conditions':[{'field':'experience.employment_details.current.title','type':'[.]','value':x} for x in ti(c)]}]+[{'field':'experience.employment_details.current.title','type':'(!)','value':x} for x in ex(c)]}}
# the same search by company name, for the tools whose search has a company-name filter
NB={'leadsforge':lambda c:{'companyNames':{'include':[nm(c)]},'leadJobTitles':{'include':ti(c),'exclude':ex(c)},'limit':3},
'dropleads':lambda c:{'filters':{'companyNames':[nm(c)],'jobTitles':ti(c),'jobTitlesExclude':ex(c)},'pagination':{'page':1,'limit':3}},
'hunter':lambda c:{'company':nm(c),'job_titles':','.join(ti(c)),'type':'personal','limit':10},
'crustdata':crustn,
'datalegion':lambda c:{'limit':3,'sql':"SELECT * FROM people WHERE company_name = '%s' AND (%s) AND %s"%(sq(nm(c)),' OR '.join(f"job_title LIKE '%{sq(x)}%'" for x in ti(c)),' AND '.join(f"job_title NOT LIKE '%{sq(x)}%'" for x in ex(c)))},
'contactout':lambda c:{'company':[nm(c)],'job_title':ti(c),'exclude_job_titles':ex(c),'current_titles_only':True,'page_size':3,'reveal_info':False},
'leadmagic':lambda c:{'company_name':nm(c),'titles':ti(c),'limit':10,'include_contact_details':False},
'lusha':lambda c:{'pagination':{'page':0,'size':10},'filters':{'companies':{'include':{'names':[nm(c)]}},'contacts':{'include':{'jobTitles':ti(c)},'exclude':{'jobTitles':ex(c)}}}},
'icypeas':lambda c:{'query':{'currentCompanyName':{'include':[nm(c)]},'currentJobTitle':{'include':ti(c),'exclude':ex(c)}},'pagination':{'size':3}},
'prospeo':lambda c:{'page':1,'filters':{'company':{'names':{'include':[nm(c)]}},'person_job_title':{'include':ti(c),'exclude':ex(c),'match_mode':'CONTAINS'}}}}
lock=threading.Lock(); stop=threading.Event(); DONE=collections.defaultdict(dict); RT=collections.Counter()
for f in os.listdir('out'):
    if f.endswith('.jsonl'):
        for l in open('out/'+f): r=json.loads(l); DONE[f[:-6]][r['k']]=r
spent=sum(json.loads(l)['cost'] for f in os.listdir('out') if f.endswith('.jsonl') for l in open('out/'+f))/1e6   # every call, redone rows too
if E.get('REDO'):
    for t,L in json.load(open(E['REDO'])).items():
        for d in L: DONE[t].pop(d,None)
def http(u,m,b,h):
    d=None
    if m=='GET': u+='?'+urllib.parse.urlencode(b) if b else ''
    else: d=json.dumps(b).encode(); h={**h,'Content-Type':'application/json'}
    try: r=urllib.request.urlopen(urllib.request.Request(u,method=m,data=d,headers={'Accept':'application/json','User-Agent':'python',**h}),timeout=150); s=r.status
    except urllib.error.HTTPError as e: r=e; s=e.code
    raw=r.read()
    try: j=json.loads(raw)
    except Exception: j={'raw':raw[:400].decode('utf8','replace')}
    return s,j,r.headers
def again(f,t):
    for a in range(7):
        if stop.is_set(): return 0,{'stopped':1},{}
        try: s,j,h=f()
        except Exception as e: s,j,h=0,{'exc':type(e).__name__},{}
        if s in(0,409,429,500,502,503,504,524): RT[t,s]+=1; time.sleep(min(45,float(h.get('Retry-After') or 0) or 2*1.7**a)+random.random()); continue
        break
    return s,j,h
def treg(t,eid,m,b,key): 
    return again(lambda:http('https://treg.to/call/'+eid,m,b,{'X-Treg-Token':E['TREG_TOKEN'],'Idempotency-Key':key}),t)
def save(t,c,s,j,cost,n=1,x=None):
    global spent
    r=dict(k=c['domain'],s=s,cost=cost,calls=n,j=j,**(x or {}))
    with lock: DONE[t][c['domain']]=r; open(f'out/{t}.jsonl','a').write(json.dumps(r)+'\n'); spent+=cost/1e6
    if (s==402 and cost_tool(t)) or spent>CAP: stop.set(); print('STOP',t,s,round(spent,2),str(j)[:200],flush=True)
cost_tool=lambda t:t not in('quickenrich','aiark','blitz')   # 402 from an own-key tool never stops the others
V=E.get('V','v1')
def g(t):
    def f(c):
        eid,m,b,_=G[t]; s,j,h=treg(t,eid,m,b(c),f'{V}-{t}-{c["domain"]}'); cost=int(h.get('X-Treg-Cost-Micro') or 0); x=None
        if t in NB and (s==200 and few(t,c,j) or s==400 and isinstance(j,dict) and j.get('error_code')=='NO_RESULTS'):   # Prospeo answers 400 NO_RESULTS for an empty search
            s2,j2,h2=treg(t,eid,m,NB[t](c),f'{V}-{t}-name-{c["domain"]}'); cost+=int(h2.get('X-Treg-Cost-Micro') or 0); x=dict(s2=s2,j2=j2)
            if s2 in(0,402,409,429,500,502,503,504,524): s=s2   # the name search failed for a passing reason: the company is tried again
        save(t,c,s,j,cost,2 if x else 1,x)
    return f
def few(t,c,j):   # fewer than 3 people after the words to leave out
    import people,re
    bad=re.compile(r'\b('+'|'.join(ex(c))+r')',re.I); return len({n.lower() for n,tl,_,_ in people.rows(t,j) or [] if n and not(tl and bad.search(tl))})<3
def leadocean(c):   # one title per call: go down the list until 3 people. Then the same by company name
    P=[];cost=0;n=0;seen=set()
    for x in ti(c):
        s,j,h=treg('leadocean','leadocean.people.search','GET',{'domain':c['domain'],'title':x,'limit':3},f'{V}-lo-{c["domain"]}-{x}'.replace(' ','_')); cost+=int(h.get('X-Treg-Cost-Micro') or 0); n+=1
        if s!=200: break
        for p in j.get('data') or []:
            i=json.dumps(p.get('profile_data'),sort_keys=True)
            if i not in seen: seen.add(i); P.append(p)
        if len(P)>=6: break
    P2=[]
    if s==200 and few('leadocean',c,{'data':P}):
        for x in ti(c):
            s2,j2,h=treg('leadocean','leadocean.people.search','GET',{'companyName':c['name'],'title':x,'limit':3},f'{V}-lo-name-{c["domain"]}-{x}'.replace(' ','_')); cost+=int(h.get('X-Treg-Cost-Micro') or 0); n+=1
            if s2!=200: break
            for p in j2.get('data') or []:
                i=json.dumps(p.get('profile_data'),sort_keys=True)
                if i not in seen: seen.add(i); P2.append(p)
            if len(P)+len(P2)>=6: break
    save('leadocean',c,s,{'data':P} if s==200 else j,cost,n,dict(s2=200,j2={'data':P2}) if P2 else None)
def wiza(c):   # filters by company name only; one person per call
    P=[];cost=0;n=0;tok=None
    for i in range(3):
        b={'size':1,'page_token':tok} if tok else {'size':1,'filters':{'job_company':[{'v':c['name'],'s':'i'}],'job_title':[{'v':x,'s':'i'} for x in ti(c)]+[{'v':x,'s':'e'} for x in ex(c)]}}
        s,j,h=treg('wiza','wiza.people.search','POST',b,f'{V}-wz-{c["domain"]}-{i}'); cost+=int(h.get('X-Treg-Cost-Micro') or 0); n+=1
        if s!=200: break
        d=j.get('data') or {}; P+=d.get('profiles') or []; tok=d.get('next_page_token')
        if not tok or not d.get('profiles'): break
    save('wiza',c,s,{'profiles':P} if s==200 else j,cost,n)
def own(t,u,b,h,b2=None):   # b2: the same search by company name
    def f(c):
        s,j,_=again(lambda:http(u,'POST',b(c),h),t); x=None
        if b2 and s==200 and few(t,c,j):
            s2,j2,_=again(lambda:http(u,'POST',b2(c),h),t); x=dict(s2=s2,j2=j2)
            if s2 in(0,402,409,429,500,502,503,504,524): s=s2
        save(t,c,s,j,0,2 if x else 1,x)
    return f
quick=own('quickenrich','https://app.quickenrich.io/api/employees/contact-finder',lambda c:dict(title=dict(include=ti(c),exclude=ex(c)),company_url=dict(include=[c['domain']],exclude=[])),{'Authorization':'Bearer '+E['QUICKENRICH_API_KEY']},lambda c:dict(title=dict(include=ti(c),exclude=ex(c)),company_name=dict(include=[c['name']],exclude=[])))
gl=own('getleads','https://app.getleads.io/api/v1/contacts/search',lambda c:dict(filters=dict(domains=[c['domain']],job_titles=ti(c)),limit=10),{'Authorization':'Bearer '+E['GETLEADS_API_KEY']},lambda c:dict(filters=dict(company_name=c['name'],job_titles=ti(c)),limit=10))
ark=own('aiark','https://api.ai-ark.com/api/developer-portal/v1/people',lambda c:dict(page=0,size=3,account=dict(domain=dict(any=dict(include=[c['domain']]))),contact=dict(experience=dict(current=dict(title=dict(any=dict(include=dict(mode='SMART',content=ti(c)),exclude=dict(mode='WORD',content=ex(c))))))))  ,{'X-TOKEN':E['AIARK_API_KEY']},lambda c:dict(page=0,size=3,account=dict(name=dict(any=dict(include=dict(mode='SMART',content=[c['name']])))),contact=dict(experience=dict(current=dict(title=dict(any=dict(include=dict(mode='SMART',content=ti(c)),exclude=dict(mode='WORD',content=ex(c)))))))))
def blitz(c):
    h={'x-api-key':E['BLITZ_API_KEY']}; B='https://api.blitz-api.ai/v2/'
    s,j,_=again(lambda:http(B+'enrichment/domain-to-linkedin','POST',{'domain':c['domain']},h),'blitz'); u=j.get('company_linkedin_url') if s==200 else None
    if u: s,j,_=again(lambda:http(B+'search/waterfall-icp-keyword','POST',dict(company_linkedin_url=u,cascade=[dict(include_title=ti(c),exclude_title=ex(c))],max_results=3),h),'blitz')
    save('blitz',c,s,j,0,2)
RUN={t:(g(t),G[t][3]) for t in G}; G['getleads']=('getleadsio.people.search','POST',lambda c:dict(filters=dict(domains=[c['domain']],job_titles=ti(c)),limit=10),4); RUN.update(leadocean=(leadocean,8),wiza=(wiza,5),quickenrich=(quick,5),getleads=(gl,4)   # GetLeads on its own key for every company
 ,aiark=(ark,2),blitz=(blitz,3))
def tool(t,S):
    f,n=RUN[t]; S=S[::5] if t in FEW and len(S)>20 else S
    S=[c for c in S if c['domain'] not in DONE[t] or DONE[t][c['domain']]['s'] in(0,402,409,429,500,502,503,504,524)]
    with ThreadPoolExecutor(n) as e: list(e.map(f,S))
    R=DONE[t].values(); print(t.ljust(14),len(R),dict(collections.Counter(r['s'] for r in R)),'$%.3f'%(sum(r['cost'] for r in R)/1e6),flush=True)
if __name__=='__main__':
    A=json.load(open(E.get('COMPANIES','companies.json'))); C=A if sys.argv[1]=='all' else A[::len(A)//int(sys.argv[1])][:int(sys.argv[1])]; only=sys.argv[2].split(',') if len(sys.argv)>2 else list(RUN)
    th=[threading.Thread(target=tool,args=(t,C)) for t in only]; [x.start() for x in th]; [x.join() for x in th]
    print('END $%.2f'%spent,dict(RT))
