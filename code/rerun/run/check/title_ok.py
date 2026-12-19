# is the job they hold there one we asked for? Each distinct title is judged once per niche, blind
import json,sys,collections,re; sys.path[:0]=['.','check']; import batch
from titles import T,EXC
C={c['domain']:c for c in json.load(open('companies.json'))}
SYS='''You decide whether a job title counts as one of the jobs someone searched for, for a list of company decision makers. Each item has the kind of company, the jobs searched for, the words that rule a job out, and one job title. For each give {"n":number,"ok":"yes|no","top":true|false}.
yes: the same job, in other words, another language, or with extra words: co-owner, owner/operator, founding partner, co-founder and CTO, President & CEO, Chairman and CEO, regional president, division president, franchise owner, CFO of a division, "Dr., owner". Shareholder, member, managing attorney or equity partner count for Partner at a law firm. A dentist (DDS, DMD, general dentist) counts where dentist or DDS was searched for. Spelling mistakes count.
no: another job that was not searched for; a person who supports the role (assistant to the CEO, chief of staff, office of the president, owner relations, owner services, owner's representative); the word used in another sense (product owner, process owner, application owner, platform owner, business partner, HR partner, channel partner, partner manager); a vice president when only president was searched for; a ruled-out word that is really part of the role; a student-club or board-committee president; an empty or meaningless title.
top: true only when the title claims to own, found or run the WHOLE company (owner, business owner, founder, CEO, president, managing partner, COO, CFO), not a branch, region, division, franchise or practice group.'''
J=[json.loads(l) for l in open('check/judge.jsonl')]; U=collections.Counter()
for r in J:
    if r['works']=='yes':
        for t in r['titles']:
            if t and t.strip(): U[C[r['id'].split('|')[0]]['niche'],re.sub(r'\s+',' ',t.strip().lower())[:160]]+=1
I=[(f'{n}|{t}',f'Company: {n}\nSearched for: {", ".join(T[n][:10])}\nRuled out: {", ".join(EXC[n])}\nTitle: {t}') for n,t in U]
if __name__=='__main__': print(len(U)); batch.run(I,SYS,'check/titles.jsonl','sonnet',size=40)
