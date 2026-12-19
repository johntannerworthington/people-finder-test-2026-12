# is the job they hold there one we asked for? Each distinct title is judged once per niche, blind
import json,sys,collections,re; sys.path[:0]=['.','check']; import batch
from titles import T,EXC
C={c['domain']:c for c in json.load(open('companies.json'))}
SYS='''You decide whether a job title counts as one of the jobs someone searched for. They want the people who LEAD sales or marketing at a company. Each item has the jobs searched for, the words that rule a job out, and one job title. For each give {"n":number,"ok":"yes|no","top":false}.
yes: the same job in other words, another language, or with extra words: VP Sales, SVP Sales, EVP Sales & Marketing, Vice President of Sales, Global Head of Marketing, Director Sales & Marketing, Chief Commercial Officer, Chief Sales Officer, VP Business Development and Sales, National Sales Director, Regional Sales Director, Director of Sales for a region or segment, Director of Digital Marketing, VP Brand Marketing, Senior Marketing Director. Spelling mistakes count.
no: a manager, representative, executive, specialist or analyst (Sales Manager, National Sales Manager, Marketing Manager, Account Executive, Account Director); someone who supports the team without leading it (sales operations, sales enablement, sales engineering, marketing analytics or marketing operations only); business development, communications, product or partnerships with no sales or marketing in the title; CEO, owner or president with no sales or marketing in the title; an empty or meaningless title.'''
J=[json.loads(l) for l in open('check/judge.jsonl')]; U=collections.Counter()
for r in J:
    if r['works']=='yes':
        for t in r['titles']:
            if t and t.strip(): U[C[r['id'].split('|')[0]]['niche'],re.sub(r'\s+',' ',t.strip().lower())[:160]]+=1
I=[(f'{n}|{t}',f'Company: {n}\nSearched for: {", ".join(T[n][:10])}\nRuled out: {", ".join(EXC[n])}\nTitle: {t}') for n,t in U]
if __name__=='__main__': print(len(U)); batch.run(I,SYS,'check/titles.jsonl','sonnet',size=40)
