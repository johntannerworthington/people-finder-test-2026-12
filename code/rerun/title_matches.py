# Every job title the title check judged, and whether it counted as a job we asked for.
# Run from the run folder (owners) or the sales-and-marketing run folder, after check/title_ok.py:
#   python3 ../../../code/rerun/title_matches.py owners|sales     -> data/rerun/<search>-title-matches.csv
#
# The titles are the ones people hold at the company on their live LinkedIn profile, or on the company's website when they
# have no profile (see check/judge.py). They are not the titles the tools returned. Each was judged once per niche by check/title_ok.py.
#
# A title is free text, and some hold a person's name, a phone number or a web address. Those are left out. A title is kept
# only when every word in it is an ordinary word:
#   - no email sign, web address, phone number or long number, and no "Dr." followed by a name
#   - no word that is the first or last name of a person who holds that title in this run
#   - no rare word (in fewer than 6 of the titles) that is a first or last name of anyone named in this run, a proper noun, or a word
#     of 5 letters or more that is not in the dictionary
# This leaves out some harmless titles too: ones with a typing mistake, a company name or a word in another language.
# Needs /usr/share/dict/words and /usr/share/dict/propernames (they are on macOS, and on Linux with a wordlist package).
import collections, csv, json, os, re, sys

sys.path.insert(0, '.')
from persons import toks

which = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'rerun')
C = {c['domain']: c for c in json.load(open('companies.json'))}
norm = lambda t: re.sub(r'\s+', ' ', t.strip().lower())[:160]   # the same key as check/title_ok.py
words = lambda s: re.findall(r'[a-z]+', s)

V = {}
for l in open('check/titles.jsonl'):
    r = json.loads(l); n, t = r['id'].split('|', 1); V[n, t] = r

# who holds each title, and every first and last name in the run
P = json.load(open('persons.json')); pid = lambda p: p['domain'] + '|' + re.sub('[^a-z* ]', '', p['names'][0].lower())
FIRST = collections.Counter(); LAST = collections.Counter(); NAMES = collections.defaultdict(set)
for p in P:
    for name in p['names']:
        t = [x.replace('*', '') for x in toks(name) if len(x) > 1]
        NAMES[pid(p)] |= {x for x in t if len(x) >= 3}
        if len(t) >= 2:
            FIRST[t[0]] += 1; LAST[t[-1]] += 1
HOLD = collections.defaultdict(set)
for l in open('check/judge.jsonl'):
    r = json.loads(l)
    if r['works'] == 'yes':
        for t in r['titles']:
            if t and t.strip():
                HOLD[C[r['id'].split('|')[0]]['niche'], norm(t)] |= NAMES[r['id']]

DICT = set(); PROPER = set()
for l in open('/usr/share/dict/words'):
    w = l.strip()
    if w:
        (DICT if w[0].islower() else PROPER).add(w.lower())
PROPER |= {l.strip().lower() for l in open('/usr/share/dict/propernames')}
SEEN = collections.Counter(w for (_, t) in V for w in set(words(t)))   # in how many titles each word appears


def in_dict(w):
    return any(x in DICT for x in (w, w.rstrip('s'), w[:-2] if w.endswith('es') else w, w[:-3] if w.endswith('ing') else w, w[:-3] + 'e' if w.endswith('ing') else w,
                                   w[:-2] if w.endswith('ed') else w, w[:-1] if w.endswith('d') else w, w[:-3] + 'y' if w.endswith('ies') else w))


def not_ordinary(w):
    if len(w) <= 2 or SEEN[w] >= 6:
        return False
    if w in PROPER or FIRST[w] >= 2 or LAST[w] >= 2:
        return True
    return len(w) > 4 and not in_dict(w)


PRIVATE = re.compile(r'@|https?:|www\.|[a-z0-9]\.(com|net|org|io|co|us|ai)\b|\d{4,}|\d{3}[-. )]\s?\d{3}|\bdr\b\.?\s+[a-z]{2,}')
keep = []; out = collections.Counter()
for (n, t), r in sorted(V.items()):
    why = 'a web address, a number or "Dr."' if PRIVATE.search(t) else 'a name of the person who holds it' if HOLD[n, t] & set(words(t)) else 'a word that is not ordinary' if any(not_ordinary(w) for w in words(t)) else None
    if why:
        out[why] += 1
    else:
        keep.append([n, t, r['ok'] if r['ok'] in ('yes', 'no') else 'no'] + (['yes' if r.get('top') else 'no'] if which == 'owners' else []))
with open(os.path.join(OUT, which + '-title-matches.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['niche', 'job title', 'counts as a job we asked for'] + (['claims to run the whole company'] if which == 'owners' else [])); w.writerows(keep)
print(which, 'titles judged', len(V), '| in the file', len(keep), dict(collections.Counter(r[2] for r in keep)), '| left out', sum(out.values()), dict(out))
