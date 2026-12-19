import json,subprocess,os,sys,time,concurrent.futures as cf
X=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,X+'..'); from titles import T,EXC
C=os.path.expanduser('~/.local/bin/clay'); W=json.load(open(X+'wf.json'))
def clay(*a):
    for i in range(6):
        r=subprocess.run([C,*a],capture_output=True,text=True)
        if r.returncode==0: return json.loads(r.stdout)
        if 'approval_required' in r.stderr or 'validation' in r.stderr: break
        time.sleep(3*(i+1))
    return dict(err=r.stderr[:900])
def start(c):
    t=T[c['niche']][:10]; return c['domain'],clay('workflows','runs','test',W['w'],'--inputs',json.dumps(dict(domain=c['domain'],name=c['name'],titles=', '.join(t),excludes=', '.join(EXC[c['niche']]),titles_or=' OR '.join(f'"{x}"' if ' ' in x else x for x in t))))
fn=lambda d:X+'raw_'+d+'.json'
done=lambda d:os.path.exists(fn(d)) and json.load(open(fn(d))).get('status') in('completed','failed')
def get(i):
    d,r=i
    if not done(d):
        j=clay('workflows','runs','get',r,'--verbose')
        if 'nodes' in j: json.dump(j,open(fn(d),'w'))
    return done(d)
if __name__=='__main__':
    A=json.load(open(X+'../companies.json')); A=A if sys.argv[1]=='all' else A[:int(sys.argv[1])]; rf=X+'runs.json'; R=json.load(open(rf)) if os.path.exists(rf) else {}
    b0=clay('credits','balance')['balance']; print('balance',b0,flush=True); todo=[c for c in A if c['domain'] not in R]
    open_={d for d in R if not done(d)}; i=0; last=0
    while i<len(todo) or open_:
        n=min(60-len(open_),len(todo)-i)
        with cf.ThreadPoolExecutor(8) as ex:
            for d,r in ex.map(start,todo[i:i+max(n,0)]):
                if 'runId' in r: R[d]=r['runId']; open_.add(d)
                else: print('ERR',d,str(r)[:400],flush=True)
            i+=max(n,0); json.dump(R,open(rf,'w')); time.sleep(8)
            L=list(open_)
            for d,ok in zip(L,ex.map(get,[(d,R[d]) for d in L])):
                if ok: open_.discard(d)
        if len(R)-last>=60 or (i>=len(todo) and not open_):
            last=len(R); sp=b0-clay('credits','balance')['balance']; print(len(R),'started',len(R)-len(open_),'done, spent',round(sp,1),flush=True)
            if sp>float(os.environ.get('CCAP','900')): print('STOP'); break
