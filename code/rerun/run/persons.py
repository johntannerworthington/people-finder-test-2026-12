# one row per unique person per company, whoever found them
import json,re,collections,unicodedata,sys
import urllib.parse
def slug(u):   # same rule as check/li2.py
    m=re.search(r'/in/([^/?#]+)',u or ''); s=urllib.parse.unquote(m.group(1)).strip() if m else ''; return s if re.match('AC[ow]A',s) else s.lower()
SUF={'jr','sr','ii','iii','iv','md','dds','dmd','esq','cpa','mba','phd','pe','rpa','cfm','ms','pa','jd','cpm','aams','cfp','dr','mr','mrs'}
def toks(n):
    n=unicodedata.normalize('NFKD',n or '').encode('ascii','ignore').decode().lower(); n=re.sub(r'\(.*?\)|".*?"',' ',n).split(',')[0]
    t=[re.sub("[^a-z*]",'',x) for x in re.split(r"[\s./]+",n.replace('-',' ').replace("'",''))]; return [x for x in t if len(x)>0 and x not in SUF]
def key(n):
    t=[x for x in toks(n) if len(x)>1]; return (t[0],t[-1]) if len(t)>1 else tuple(t)
NICK=[('mike','michael'),('rob','robert'),('bob','robert'),('bill','william'),('will','william'),('jim','james'),('tom','thomas'),('dave','david'),('dan','daniel'),('steve','stephen'),('steve','steven'),('stephen','steven'),('chris','christopher'),('matt','matthew'),('joe','joseph'),('tony','anthony'),('greg','gregory'),('jeff','jeffrey'),('ken','kenneth'),('ed','edward'),('rick','richard'),('dick','richard'),('rich','richard'),('nick','nicholas'),('ben','benjamin'),('sam','samuel'),('andy','andrew'),('drew','andrew'),('don','donald'),('ron','ronald'),('tim','timothy'),('pat','patrick'),('kathy','kathleen'),('liz','elizabeth'),('beth','elizabeth'),('sue','susan'),('debbie','deborah'),('jen','jennifer'),('jenny','jennifer'),('kate','katherine'),('alex','alexander'),('josh','joshua'),('zach','zachary'),('charlie','charles'),('chuck','charles'),('larry','lawrence'),('jerry','gerald'),('doug','douglas'),('phil','philip'),('ray','raymond'),('fred','frederick'),('marty','martin'),('russ','russell'),('vince','vincent'),('walt','walter'),('becky','rebecca'),('cindy','cynthia'),('jon','jonathan'),('mick','michael'),('brad','bradley'),('gene','eugene'),('pam','pamela'),('barb','barbara'),('vicki','victoria'),('abe','abraham'),('nate','nathan'),('pete','peter'),('randy','randall'),('terry','terrence'),('wes','wesley'),('jake','jacob')]
NS={frozenset(x) for x in NICK}
samef=lambda a,b:a==b or frozenset((a,b)) in NS or (min(len(a),len(b))>=3 and (a.startswith(b) or b.startswith(a)))
def build(rows):
    by=collections.defaultdict(list)
    for r in rows: by[r['domain']].append(r)
    out=[]; hid=[]
    for d,L in by.items():
        G=[]
        for r in sorted(L,key=lambda r:not r['li']):
            if r['tool'].startswith('apollo'): continue
            s=slug(r['li']); k=key(r['name']); g=None
            for x in G:
                if s and s in x['li']: g=x; break
            if not g and len(k)==2:
                for x in G:
                    if any(len(q)==2 and q[1]==k[1] and samef(q[0],k[0]) for q in x['keys']): g=x; break   # one person, two profiles: both are read
            if not g: g=dict(domain=d,li=[],keys=[],names=[],titles=[],tools={}); G.append(g)
            if s and s not in g['li']: g['li'].append(s)
            if k not in g['keys']: g['keys'].append(k)
            if r['name'] not in g['names']: g['names'].append(r['name'])
            g['tools'].setdefault(r['tool'],r['title'])
        for r in L:
            if not r['tool'].startswith('apollo'): continue
            t=r['name'].split(); f=toks(t[0])[0] if toks(t[0]) else ''; m=re.match(r"([^*]*)\*+(.*)",t[-1].lower()) if len(t)>1 else None
            h=[x for x in G if m and any(len(q)==2 and samef(q[0],f) and q[1].startswith(re.sub('[^a-z]','',m.group(1))) and q[1].endswith(re.sub('[^a-z]','',m.group(2))) for q in x['keys'])]
            if len(h)>=1: h[0]['tools'].setdefault(r['tool'],r['title'])
            else:
                g=next((x for x in G if x.get('hidden') and x['names']==[r['name']]),None)
                if g: g['tools'].setdefault(r['tool'],r['title'])
                else: g=dict(domain=d,li=[],keys=[],names=[r['name']],titles=[],tools={r['tool']:r['title']},hidden=True); G.append(g); hid.append(r)
        out+=G
    for i,g in enumerate(out): g['id']=i
    return out,hid
if __name__=='__main__':
    P,h=build(json.load(open('people.json'))); json.dump(P,open('persons.json','w')); print(len(P),'people; apollo hidden',len(h),'of',sum(any(t.startswith('apollo') for t in p['tools']) for p in P),'| no linkedin',sum(not p['li'] and not p.get('hidden') for p in P),'| two profiles',sum(len(p['li'])>1 for p in P))
