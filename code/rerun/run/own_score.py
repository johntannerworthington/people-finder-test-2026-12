# right person with a working email FROM THE TOOL ITSELF (BounceBan: deliverable or risky). Two picks per tool: API order, ranked pick.
import json,os,sys,glob,collections; sys.path[:0]=['.','check']
from score import R,C,ST,P,pid
OWN={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob('own/*.json')}; OKS=('right','not believable')
def emails(): return {e for t,O in OWN.items() for q in (t,t+'~rank') for L in R[q].values() for i,s in L if s in OKS and (e:=O.get(i))}
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='check':
        from emails import bb; bb(emails())
    BB=json.load(open('check/bb.json')) if os.path.exists('check/bb.json') else {}
    ok=lambda e:bool(e) and BB.get(e,{}).get('r') in('deliverable','risky'); out=[]
    for t,O in OWN.items():
        row=[t]
        for q in (t,t+'~rank'):
            rp=[(d,i) for d,L in R[q].items() for i,s in L if s in OKS]; row+= [len({d for d,_ in rp}),len({d for d,i in rp if ok(O.get(i))})]
        em=[O[i] for d,i in rp if O.get(i)]; out.append((row,dict(collections.Counter(BB.get(e,{}).get('r','not checked') for e in em))))
    print('tool | right named, reached (API order) | right named, reached (ranked pick) | its emails on right people')
    for row,res in sorted(out,key=lambda x:-x[0][2]): print(f"{row[0]:13}{row[1]:5}{row[2]:5} |{row[3]:5}{row[4]:5} | {res}")
