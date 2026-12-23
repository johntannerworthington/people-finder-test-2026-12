# What every tool was given, as files anyone can load: the companies, the job titles and the words that rule a title out.
# Run from the run folder (owners) or the sales-and-marketing run folder:
#   python3 ../../../code/rerun/inputs.py owners|sales
# Writes to data/rerun/:
#   <search>-input.csv and <search>-input.json   one row per company, in random order (fixed seed), so the first 100 rows are a fair sample
#   <search>-job-titles.csv                      the job titles and ruled-out words for each niche
#   company-linkedin-pages.csv                   the LinkedIn pages the name check took as each company's own
import csv, json, os, random, re, sys, collections

sys.path.insert(0, '.')
from titles import T, EXC   # the run folder's own copy: code/rerun/run/titles.py, or code/rerun/run/sales/titles.py

which = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'rerun')
C = sorted(json.load(open('companies.json')), key=lambda c: c['domain'])
random.Random(2026).shuffle(C)
titles = lambda c: T[c['niche']][:10]   # every tool got at most the first 10


def write(name, head, rows):
    with open(os.path.join(OUT, name), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(head); w.writerows(rows)


write(which + '-input.csv', ['company website', 'company name', 'niche', 'job titles', 'words that rule a title out'],
      [[c['domain'], c['name'], c['niche'], '; '.join(titles(c)), '; '.join(EXC[c['niche']])] for c in C])
json.dump([dict(company_website=c['domain'], company_name=c['name'], niche=c['niche'], job_titles=titles(c), words_that_rule_a_title_out=EXC[c['niche']]) for c in C],
          open(os.path.join(OUT, which + '-input.json'), 'w'), indent=1, ensure_ascii=False)

n = collections.Counter(c['niche'] for c in C)
write(which + '-job-titles.csv', ['niche', 'companies', 'job titles, in the order every tool got them', 'words that rule a title out'],
      [[k, n[k], '; '.join(T[k][:10]), '; '.join(EXC[k])] for k in sorted(n)])

# The LinkedIn pages the name check took as each company's own. Same rule as known() in run/check/judge.py: the page on the company list,
# the page Blitz gave for the website, and the page Icypeas showed on people whose company website is this one. Both searches add to one file.
slug = lambda u: (re.search(r'/company/([^/?#]+)', u or '') or [0, ''])[1].lower()
K = collections.defaultdict(set); F = os.path.join(OUT, 'company-linkedin-pages.csv')
if os.path.exists(F):
    for r in csv.DictReader(open(F)):
        K[r['company website']] |= set(r['LinkedIn company pages'].split('; '))
for c in C:
    K[c['domain']].add(slug(c.get('linkedin')))
for l in open('out/blitz.jsonl'):
    r = json.loads(l); K[r['k']].add(slug((r['j'] or {}).get('company_linkedin_url') if isinstance(r['j'], dict) else ''))
for l in open('out/icypeas.jsonl'):
    r = json.loads(l)
    for p in (r['j'].get('leads') or []) if isinstance(r['j'], dict) else []:
        if r['k'] in (p.get('lastCompanyWebsite') or ''):
            K[r['k']].add(slug(p.get('lastCompanyUrl')))
rows = [[d, '; '.join(sorted(v - {''}))] for d, v in sorted(K.items()) if v - {''}]
write('company-linkedin-pages.csv', ['company website', 'LinkedIn company pages'], rows)
print('company-linkedin-pages.csv', len(rows), 'companies', sum(len(r[1].split('; ')) for r in rows), 'pages')
print(which, len(C), 'companies | first 100 by group', dict(collections.Counter(c['group'] for c in C[:100])), '| by size', dict(collections.Counter(c['size'] for c in C[:100])))
