# small helper: ask Claude (claude -p) about many short items at once, saved as it goes
import json,os,re,subprocess,threading,sys,time
from concurrent.futures import ThreadPoolExecutor
def run(items,system,out,model='haiku',size=25,threads=8):   # items: [(id,text)]
    D={}
    if os.path.exists(out):
        for l in open(out): r=json.loads(l); D[r['id']]=r
    T=[x for x in items if x[0] not in D]; L=threading.Lock(); n=[0,0]; print(out,len(items),'items,',len(T),'to do',flush=True)
    def one(B):
        msg='\n\n'.join(f'### {i+1}\n{t}' for i,(_,t) in enumerate(B))+f'\n\nAnswer with a JSON array of exactly {len(B)} objects, in order, each with "n". JSON only.'
        for a in range(3):
            r=subprocess.run(['claude','-p','--model',model,'--system-prompt',system,'--tools','','--strict-mcp-config','--setting-sources','','--no-session-persistence'],input=msg,capture_output=True,text=True,cwd=__import__('tempfile').gettempdir(),env={k:v for k,v in os.environ.items() if k not in('ANTHROPIC_API_KEY','CLAUDECODE')})
            m=re.search(r'\[.*\]',r.stdout,re.S)
            try: J=json.loads(m.group(0)); J={int(x['n']):x for x in J}; assert len(J)>=len(B)*.9; break
            except Exception: J=None; time.sleep(4*(a+1))
        with L:
            n[0]+=1
            if not J: n[1]+=1; print('failed batch',(r.stdout or r.stderr)[:200],flush=True); return
            with open(out,'a') as f:
                for i,(k,_) in enumerate(B):
                    if i+1 in J: f.write(json.dumps({**J[i+1],'id':k})+'\n')
            if n[0]%20==0: print(n[0],'batches',n[1],'failed',flush=True)
    with ThreadPoolExecutor(threads) as e: list(e.map(one,[T[i:i+size] for i in range(0,len(T),size)]))
    print('END',out,n,flush=True)
