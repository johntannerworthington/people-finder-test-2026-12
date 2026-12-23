#!/usr/bin/env python3
"""Score your own people finder the way this test scored its tools.

    python3 code/your_tool/check.py owners my-answers.csv
    python3 code/your_tool/check.py sales  my-answers.csv
    python3 code/your_tool/check.py owners my-answers.csv --first 100     # you searched only the first 100 rows of the input file

my-answers.csv has one row per person, in the order your API returned them:
    company website, name, job title, linkedin, email
See docs/test-your-own-tool.md for the whole walk-through, and example_run.py for a script that writes this file.

It follows the steps of the test, each one taken from the script named beside it (all in code/rerun/run/):
  1. the first 3 people per company, after dropping ruled-out titles           people.py
  2. one row per person                                                        persons.py
  3. the live LinkedIn profile of each person                                  check/li2.py
  4. no profile: a LinkedIn search by name and company, and Google             check/find.py
  5. does the person work at the company today?                                check/judge.py
  6. is the job they hold there one that was asked for?                        check/title_ok.py
  7. is a claim to own or run a large company believable?                      check/believable.py
  8. the verdict for each person                                               check/status.py
  9. your email for each right person, checked by BounceBan                    check/emails.py, own_score.py
 10. coverage, and your tool beside every tool in the test                     ../reach.py, ../site_data.py

The prompts are read from those scripts when this one runs, so the wording is the wording the test used.

You need TREG_TOKEN, SERPER_API_KEY and BOUNCEBAN_API_KEY (in .env at the top of the repo, or in your shell), and Claude Code
signed in (the `claude` command), because steps 5 to 7 ask it to read the evidence.

Everything is saved as it goes in private/your-tool/<name>/<search>/, so a run that stops can be started again and nothing is
paid for twice. That folder holds people's names and emails. It is not committed (private/ is in .gitignore).
"""
import ast, collections, csv, hashlib, json, math, os, random, re, shutil, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RUN = os.path.join(ROOT, 'code', 'rerun', 'run'); DATA = os.path.join(ROOT, 'data', 'rerun')
sys.path[:0] = [RUN, os.path.join(RUN, 'check')]
import persons   # the test's rule for "these two rows are one person"
import batch     # the test's helper that asks Claude Code about many short items at once

TOOL = 'yours'
OKS = ('right', 'not believable')   # a claim that is not believable still counts when your email for the person works (own_score.py)
norm = lambda t: re.sub(r'\s+', ' ', t.strip().lower())[:160]
pid = lambda p: p['domain'] + '|' + re.sub('[^a-z* ]', '', p['names'][0].lower())
pc = lambda a, b: int(Fraction(1000 * a, b) + Fraction(1, 2)) / 10 if b else 0.0   # one decimal, halves up, as in reach.py


def prompt(path):
    """The SYS prompt of one of the test's scripts, read from its source without running it."""
    for node in ast.parse(open(os.path.join(RUN, path)).read()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'SYS':
            return ast.literal_eval(node.value)
    raise SystemExit('no SYS prompt in ' + path)


def rows_of(name):
    return list(csv.DictReader(open(os.path.join(DATA, name), newline='')))


def jsonl(path, key):
    D = {}
    if os.path.exists(path):
        for l in open(path):
            r = json.loads(l)
            if path.endswith('li.jsonl') and r[key] in D and D[r[key]]['found'] and not r['found']:
                continue
            D[r[key]] = r
    return D


# ---------------------------------------------------------------- the outside services
LOCK = threading.Lock()
RETRY = (0, 409, 429, 500, 502, 503, 504, 524)


def http(url, method='GET', body=None, headers=None, timeout=120):
    data = None
    if method == 'GET' and body:
        url += '?' + urllib.parse.urlencode(body)
    elif body is not None:
        data = json.dumps(body).encode(); headers = {**(headers or {}), 'Content-Type': 'application/json'}
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, method=method, data=data, headers={'Accept': 'application/json', 'User-Agent': 'python', **(headers or {})}), timeout=timeout); s = r.status
    except urllib.error.HTTPError as e:
        r = e; s = e.code
    except Exception:
        return 0, {}, {}
    raw = r.read()
    try:
        j = json.loads(raw)
    except Exception:
        j = {'raw': raw[:400].decode('utf8', 'replace')}
    return s, j, r.headers


def again(call):
    """A failed request (timeout, 429, 5xx) is tried again, up to 7 times, as in tools.py."""
    for a in range(7):
        s, j, h = call()
        if s not in RETRY:
            break
        time.sleep(min(45, float((h or {}).get('Retry-After') or 0) or 2 * 1.7 ** a) + random.random())
    return s, j, h


def treg(endpoint, params, key):
    """One call through Treg (treg.to), the reseller the test used for live LinkedIn data. Returns status, answer, cost in millionths of a dollar."""
    s, j, h = again(lambda: http('https://treg.to/call/' + endpoint, 'GET', params, {'X-Treg-Token': os.environ['TREG_TOKEN'], 'Idempotency-Key': key}, 150))
    if s in (401, 402):
        raise SystemExit(f'Treg refused the call ({s}): check TREG_TOKEN and the balance on the account. Run the same command again to carry on.')
    return s, j, int((h or {}).get('X-Treg-Cost-Micro') or 0)


def serper(q):
    """Google results through Serper, as in check/find.py."""
    rq = urllib.request.Request('https://google.serper.dev/search', data=json.dumps(dict(q=q, gl='us')).encode(), headers={'X-API-KEY': os.environ['SERPER_API_KEY'], 'Content-Type': 'application/json'})
    for a in range(4):
        try:
            return json.load(urllib.request.urlopen(rq, timeout=40))
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                raise SystemExit('Serper refused the call: check SERPER_API_KEY.')
            time.sleep(2 * (a + 1))
        except Exception:
            time.sleep(2 * (a + 1))
    return None


def ask(items, system, out, size):
    """Ask Claude Code (Sonnet) about many short items. Answers are saved in `out`, one line each, and never asked for twice."""
    batch.run(items, system, out, 'sonnet', size=size)
    return jsonl(out, 'id')


def bounceban(emails, path):
    """BounceBan's verdict for every email, as in check/emails.py. Saved in bb.json."""
    B = json.load(open(path)) if os.path.exists(path) else {}
    H = {'Authorization': os.environ['BOUNCEBAN_API_KEY']}; todo = sorted(set(emails) - set(B))
    for i in range(0, len(todo), 2000):
        s, j, _ = again(lambda: http('https://api.bounceban.com/v1/verify/bulk', 'POST', {'emails': todo[i:i + 2000]}, H))
        if s != 200 or 'id' not in j:
            raise SystemExit(f'BounceBan refused the list ({s}): {str(j)[:200]}. Check BOUNCEBAN_API_KEY and its credits, then run the same command again.')
        while again(lambda: http('https://api.bounceban.com/v1/verify/bulk/status', 'GET', {'id': j['id']}, H))[1].get('status') != 'finished':
            time.sleep(8)
        cur = ''
        while True:
            d = again(lambda: http('https://api.bounceban.com/v1/verify/bulk/dump', 'GET', {'id': j['id'], 'page_size': 1000, **({'cursor': cur} if cur else {})}, H))[1]
            for x in d.get('items') or []:
                B[x['email'].lower()] = {'r': x.get('result'), 'ca': bool(x.get('is_accept_all'))}
            if not d.get('items') or not d.get('cursor') or d['cursor'] == cur:
                break
            cur = d['cursor']
        json.dump(B, open(path + '.tmp', 'w')); os.replace(path + '.tmp', path)
    return B


# ---------------------------------------------------------------- reading your answers
HEAD = dict(domain=('company website', 'website', 'domain', 'company_website', 'company domain', 'company_domain', 'url'),
            name=('name', 'full name', 'full_name', 'person'), first=('first name', 'first_name', 'firstname'), last=('last name', 'last_name', 'lastname'),
            title=('job title', 'title', 'job_title', 'position'), li=('linkedin', 'linkedin url', 'linkedin_url', 'linkedin profile', 'linkedin_profile'),
            email=('email', 'work email', 'work_email'))


def site(u):
    u = re.sub(r'^[a-z]+://', '', (u or '').strip().lower()); u = u.split('/')[0].split('?')[0]
    return u[4:] if u.startswith('www.') else u


def read_answers(path, C):
    L = list(csv.DictReader(open(path, newline='', encoding='utf-8-sig')))
    if not L:
        raise SystemExit(path + ' has no rows')
    col = {k: next((h for h in L[0] if h and h.strip().lower() in v), None) for k, v in HEAD.items()}
    if not col['domain'] or not (col['name'] or (col['first'] and col['last'])):
        raise SystemExit(f'{path} needs the columns "company website" and "name". It has: {", ".join(h for h in L[0] if h)}')
    g = lambda r, k: (r.get(col[k]) or '').strip() if col[k] else ''
    by = collections.defaultdict(list); unknown = set()
    for r in L:
        d = site(g(r, 'domain'))
        if d not in C:
            unknown.add(d); continue
        by[d].append(dict(domain=d, name=g(r, 'name') or (g(r, 'first') + ' ' + g(r, 'last')).strip(), title=g(r, 'title'), li=g(r, 'li'), email=g(r, 'email'), co='', tool=TOOL))
    if unknown:
        print(f'  {len(unknown)} websites in your file are not among the companies searched and were skipped, for example: {", ".join(sorted(unknown)[:3])}')
    return by


def first3(L, ruled_out):
    """The first 3 people in the order given, after dropping people with no name, repeats, and ruled-out titles (take() in people.py)."""
    bad = re.compile(r'\b(' + '|'.join(ruled_out) + r')', re.I); seen = set(); K = []
    for r in L:
        if not r['name'] or r['name'].lower() in seen or (r['title'] and bad.search(r['title'])):
            continue
        seen.add(r['name'].lower()); K.append(r)
    return K[:3]


# ---------------------------------------------------------------- live LinkedIn profiles and Google
def keep(e):
    """The part of a live profile the check reads (li2.py)."""
    if not e:
        return None
    f = lambda L: [{k: (x.get(k) if k != 'endDate' else (x.get(k) or {}).get('text')) for k in ('position', 'companyName', 'companyLinkedinUrl', 'companyUniversalName', 'duration', 'endDate')} for x in L or []]
    return dict(name=((e.get('firstName') or '') + ' ' + (e.get('lastName') or '')).strip(), headline=e.get('headline'), url=e.get('linkedinUrl'), loc=(e.get('location') or {}).get('linkedinText'), cur=f(e.get('currentPosition')), exp=f(e.get('experience')))


def profiles(slugs, path):
    D = jsonl(path, 'k'); todo = [k for k in sorted(set(slugs) - {''}) if k not in D or D[k]['s'] != 200]; n = [0]
    print(f'  live LinkedIn profiles: {len(set(slugs) - {""})}, to look up now: {len(todo)}', flush=True)

    def one(k):
        s, j, cost = treg('harvestapi.linkedin.user.profile.main', {'main': 'true', ('profileId' if re.match('AC[ow]A', k) else 'publicIdentifier'): k}, 'yt-li-' + re.sub('[^A-Za-z0-9-]', '', k) + '-' + format(sum(map(ord, k)), 'x'))
        e = (j or {}).get('element') if isinstance(j, dict) else None
        with LOCK:
            open(path, 'a').write(json.dumps(dict(k=k, s=s, cost=cost, found=bool(e), p=keep(e), e=None if e else str(j)[:160])) + '\n'); n[0] += cost
    with ThreadPoolExecutor(20) as ex:
        list(ex.map(one, todo))
    if todo:
        print(f'    cost ${n[0] / 1e6:.2f}', flush=True)
    return jsonl(path, 'k')


def find(P, C, LI, path):
    """People with no live profile from the link you gave: look them up on LinkedIn by name and company, and read what Google has (find.py)."""
    D = jsonl(path, 'id'); T = [p for p in P if not any(LI.get(k, {}).get('found') for k in p['li']) and (pid(p) not in D or D[pid(p)]['google'] is None)]; n = [0]
    print(f'  people with no live profile, to look up by name now: {len(T)}', flush=True)
    top = lambda j: None if j is None else [dict(t=x.get('title'), u=x.get('link'), s=x.get('snippet')) for x in j.get('organic') or []][:8]

    def hit(p, e):
        a, b = persons.key(p['names'][0]), persons.key(e.get('name') or ''); return len(a) == 2 and len(b) == 2 and a[1] == b[1] and persons.samef(a[0], b[0])

    def one(p):
        c = C[p['domain']]; i = pid(p); nm = p['names'][0]; cost = 0; S = []
        for a, q in enumerate([{'search': nm, 'keywordsCompany': c['name']}, {'search': nm + ' ' + c['name']}]):
            s, j, k = treg('harvestapi.linkedin.profile.search', {**q, 'page': 1}, f'yt-hs-{a}-' + re.sub('[^a-z0-9]', '_', i)); cost += k
            S += [(e.get('publicIdentifier'), e.get('name'), e.get('position')) for e in (j or {}).get('elements') or [] if e.get('publicIdentifier') and hit(p, e)]
            if S:
                break
        r = dict(id=i, li=list({x[0]: x for x in S}.values())[:3], google=top(serper(f'"{nm}" {c["name"]}')), site=top(serper(f'site:{p["domain"]} "{nm}"')), cost=cost)
        with LOCK:
            open(path, 'a').write(json.dumps(r) + '\n'); n[0] += cost
    with ThreadPoolExecutor(10) as ex:
        list(ex.map(one, T))
    if T:
        print(f'    cost ${n[0] / 1e6:.2f}', flush=True)
    return jsonl(path, 'id')


# ---------------------------------------------------------------- does the person work there today? (judge.py)
_STOP = {'the', 'inc', 'llc', 'co', 'company', 'group', 'corp', 'corporation', 'ltd', 'of', 'and', 'associates', 'services', 'solutions', 'pc', 'pllc', 'llp', 'law', 'firm', 'dental', 'management', 'property', 'staffing', 'agency'}
_tk = lambda s: {w for w in re.findall(r'[a-z0-9]+', (s or '').lower()) if w not in _STOP and len(w) > 1}


def sim(co, c):
    """Does the company name on a LinkedIn position look like the company? LinkedIn links some positions to the wrong page."""
    a = _tk(co); b = _tk(c['name']); root = c['domain'].split('.')[0]; sq = re.sub('[^a-z0-9]', '', (co or '').lower())
    return bool(a & b) or root in sq or (len(sq) > 3 and sq in re.sub('[^a-z0-9]', '', c['name'].lower())) or ''.join(w[0] for w in re.findall(r'[a-z0-9]+', (co or '').lower())) == root


def evidence(p, LI, FI, KN):
    E = []; PL = []; S = [k for k in p['li']] + [x[0].lower() for x in (FI.get(pid(p)) or {}).get('li', []) if x[0]]
    for k in S[:3]:
        r = LI.get(k)
        if not r or not r['found']:
            continue
        q = r['p']; pos = []; seen = set()
        for x in (q['cur'] or []) + (q['exp'] or []):
            i = (x['position'], x['companyName'])
            if i in seen:
                continue
            seen.add(i); sl = (re.search(r'/company/([^/?#]+)', x.get('companyLinkedinUrl') or '') or [0, ''])[1].lower(); same = bool(sl and sl in KN[p['domain']])
            PL.append(dict(t=x['position'] or '', co=x['companyName'], now=(x.get('endDate') or 'Present') == 'Present', same=same))
            pos.append(f"{len(PL)}. {x['position'] or '(no title)'} at {x['companyName']}{' [SAME PAGE]' if same else ''}, {x.get('endDate') or 'Present'}, {x.get('duration') or ''}")
        E.append(f"LIVE LINKEDIN PROFILE: {q['name']} | headline: {q['headline']} | {q['loc']}\n" + '\n'.join(pos[:9]))
    f = FI.get(pid(p))
    if f and not E:
        for n, L in (('THE COMPANY WEBSITE', f.get('site')), ('GOOGLE', f.get('google'))):
            if L:
                E.append(n + ':\n' + '\n'.join(f"- {x['t']} | {x['u']} | {x['s']}" for x in L[:5]))
    return E, PL, [LI[k]['p']['headline'] for k in S[:3] if (LI.get(k) or {}).get('found')]


def judge(P, C, LI, FI, KN, path):
    I = []; X = {}; R = []
    for p in P:
        c = C[p['domain']]; E, PL, H = evidence(p, LI, FI, KN); X[pid(p)] = (p, E, PL, H)
        # a current position that links to the company's own LinkedIn page, under a name that looks like the company, is a yes by rule; the rest is read
        if E and not any(x['now'] and x['same'] and sim(x['co'], c) for x in PL):
            I.append((pid(p), f"TARGET COMPANY: {c['name']} ({c['domain']}), {c['niche']}\nPERSON: {p['names'][0]}\n" + '\n'.join(E)))
    h = lambda i, t: i + '#' + hashlib.md5(t.encode()).hexdigest()[:8]; KEY = {i: h(i, t) for i, t in I}
    W = ask(list({h(i, t): (h(i, t), t) for i, t in I}.values()), prompt('check/judge.py'), path, 25)
    for i, (p, E, PL, H) in X.items():
        same = [x['t'] for x in PL if x['now'] and x['same'] and sim(x['co'], C[p['domain']])]; nm = C[p['domain']]['name'].lower()
        if not E:
            r = dict(works='unclear', titles=[], by='no evidence')
        elif same:
            r = dict(works='yes', titles=same + [x['t'] for x in PL if x['now'] and not x['same'] and x['co'] and x['co'].lower() == nm], by='rule')
        elif KEY.get(i) in W:
            q = W[KEY[i]]; at = [PL[k - 1] for k in q.get('at') or [] if isinstance(k, int) and 0 < k <= len(PL)]; w = q.get('works') if q.get('works') in ('yes', 'left', 'never') else 'unclear'
            if PL and w == 'yes' and not any(x['now'] for x in at):
                w = 'left' if at else 'unclear'
            r = dict(works=w, titles=[x['t'] for x in at if x['now']] if PL else [q.get('title') or ''], by='read')
        else:
            continue   # Claude gave no answer for this person: they stay unconfirmed. Run the same command again to ask once more
        R.append(dict(id=i, src='linkedin' if PL or H else 'web' if E else 'none', head=H[:2], other=[x['t'] + ' at ' + str(x['co']) for x in PL if x['now'] and x['t'] not in r['titles']][:4], npos=len(PL), **r))
    return R


# ---------------------------------------------------------------- is the job one that was asked for? (title_ok.py)
def title_check(J, C, which, path):
    """The published verdicts first (data/rerun/<search>-title-matches.csv). A title that is not there is judged with the test's prompt."""
    TI = {r['niche'] + '|' + r['job title']: dict(ok=r['counts as a job we asked for'], top=r.get('claims to run the whole company') == 'yes') for r in rows_of(which + '-title-matches.csv')}
    U = {(C[r['id'].split('|')[0]]['niche'], norm(t)) for r in J if r['works'] == 'yes' for t in r['titles'] if t and t.strip()}
    new = sorted((n, t) for n, t in U if n + '|' + t not in TI); by = {c['niche']: c for c in C.values()}
    print(f'  titles held by the people who work there: {len(U)}, already judged in the test: {len(U) - len(new)}, to judge now: {len(new)}', flush=True)
    I = [(f'{n}|{t}', f"Company: {n}\nSearched for: {', '.join(by[n]['titles'])}\nRuled out: {', '.join(by[n]['exc'])}\nTitle: {t}") for n, t in new]
    TI.update(ask(I, prompt('sales/check/title_ok.py' if which == 'sales' else 'check/title_ok.py'), path, 40) if I else {})
    return TI


def best(r, C, TI):
    n = C[r['id'].split('|')[0]]['niche']; X = [(t, TI.get(n + '|' + norm(t))) for t in r['titles'] if t and t.strip()]
    ok = [(t, q) for t, q in X if q and q['ok'] == 'yes']; return (ok or X or [(None, None)])[0], bool(ok), bool(ok) and all(q.get('top') for _, q in ok)


# ---------------------------------------------------------------- is a claim to run a large company believable? (believable.py)
def believable(J, C, TI, work):
    G = collections.defaultdict(list)
    for r in J:
        if r['works'] == 'yes':
            (t, q), ok, top = best(r, C, TI)
            if ok and top:
                G[r['id'].split('|')[0]].append((r, t))
    big = lambda c: c['group'] == 'Large' or c['size'] in ('51-200', '201-1000', '1001-10000', '10001+')
    D = {d: L for d, L in G.items() if big(C[d]) or len(L) >= 4}
    F = os.path.join(work, 'leaders.json'); LD = json.load(open(F)) if os.path.exists(F) else {}

    def google(d):
        j = serper(f'{C[d]["name"]} {d} CEO president owner founder leadership team')
        return d, None if j is None else ([('Google box', json.dumps(j.get('knowledgeGraph') or j.get('answerBox'))[:500])] if j.get('knowledgeGraph') or j.get('answerBox') else []) + [(x.get('title'), x.get('snippet')) for x in j.get('organic') or []][:8]
    with ThreadPoolExecutor(10) as ex:
        LD.update(dict(ex.map(google, [d for d in D if not LD.get(d)])))
    json.dump(LD, open(F, 'w')); I = []
    for d, L in D.items():
        c = C[d]
        I.append((json.dumps([d] + [r['id'] for r, _ in L]), f"COMPANY: {c['name']} ({d}), {c['niche']}, staff {c['size']}\nGOOGLE:\n" + '\n'.join(f'- {a} | {b}' for a, b in LD.get(d) or []) + '\nPEOPLE:\n'
                  + '\n'.join(f"{i + 1}. {r['id'].split('|')[1]}: {t} | headline: {(r['head'] or [''])[0]} | jobs on profile: {r['npos']} | other current: {'; '.join(r['other'][:3])}" for i, (r, t) in enumerate(L))))
    print(f'  claims to own or run a larger company, to compare with Google: {sum(map(len, D.values()))} people at {len(D)} companies', flush=True)
    FK = set()
    for k, r in (ask(I, prompt('check/believable.py'), os.path.join(work, 'believable.jsonl'), 8) if I else {}).items():
        ids = json.loads(k)
        FK |= {ids[i] for i in r.get('fake') or [] if isinstance(i, int) and 0 < i < len(ids)}
    return FK


# ---------------------------------------------------------------- your tool beside the tools in the test
def luck(x, y):
    """The chance of a gap this big if the two tools were really equal: an exact paired test on the companies only one of them reached (site_data.py)."""
    n = x + y; return 1.0 if not n else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n)


def beside(which, D, reach):
    T = collections.defaultdict(dict)
    for r in rows_of(which + '-results-by-company.csv'):
        if r['reached'] != '' and r['company website'] in D:
            T[r['tool']][r['company website']] = r['reached'] == '1'
    out = []
    for t, R in T.items():
        mine = {d for d in reach if d in R}; its = {d for d, v in R.items() if v}
        out.append((pc(len(its), len(R)), t, len(R), pc(len(mine), len(R)), len(mine & its), len(mine - its), len(its - mine), luck(len(its - mine), len(mine - its))))
    return sorted(out, key=lambda x: -x[0])


# ---------------------------------------------------------------- the run
def main(argv):
    if len(argv) < 2 or argv[0] not in ('owners', 'sales'):
        raise SystemExit(__doc__)
    which, answers = argv[0], argv[1]; opt = dict(zip(argv[2::2], argv[3::2]))
    env = os.path.join(ROOT, '.env')
    if os.path.exists(env):
        for l in open(env):
            m = re.match(r'\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$', l)
            if m and not l.lstrip().startswith('#'):
                os.environ.setdefault(m.group(1), m.group(2).strip('"\''))
    missing = [k for k in ('TREG_TOKEN', 'SERPER_API_KEY', 'BOUNCEBAN_API_KEY') if not os.environ.get(k)]
    if missing or not shutil.which('claude'):
        raise SystemExit('Before this can run: ' + ' '.join([f'set {", ".join(missing)} (see .env.example).'] * bool(missing) + ['Install Claude Code and sign in, so the `claude` command works.'] * (not shutil.which('claude'))))

    # the companies you searched, and what was asked for at each one
    INP = json.load(open(os.path.join(DATA, which + '-input.json'))); INP = INP[:int(opt['--first'])] if '--first' in opt else INP
    more = {r['domain']: r for r in rows_of('companies.csv')}
    C = {c['company_website']: dict(domain=c['company_website'], name=c['company_name'], niche=c['niche'], titles=c['job_titles'], exc=c['words_that_rule_a_title_out'],
                                    group=more[c['company_website']]['group'], size=more[c['company_website']]['size']) for c in INP}
    KN = collections.defaultdict(set, {r['company website']: set(r['LinkedIn company pages'].split('; ')) for r in rows_of('company-linkedin-pages.csv')})
    name = re.sub('[^A-Za-z0-9_-]', '-', opt.get('--name') or os.path.splitext(os.path.basename(answers))[0])
    work = os.path.join(ROOT, 'private', 'your-tool', name, which); os.makedirs(work, exist_ok=True); W = lambda f: os.path.join(work, f)
    print(f'{which} search, {len(C):,} companies. Working files: {os.path.relpath(work, ROOT)}', flush=True)

    # 1 and 2: the first 3 people per company, one row per person
    A = read_answers(answers, C); rows = [r for d, L in A.items() for r in first3(L, C[d]['exc'])]
    P, _ = persons.build(rows); named = {r['domain'] for r in rows}
    OWN = {}   # your email for each person. Hidden emails (with a *) do not count
    for r in rows:
        e = r['email'].lower().strip()
        p = next((p for p in P if p['domain'] == r['domain'] and r['name'] in p['names']), None)
        if p and '@' in e and '*' not in e:
            OWN.setdefault(pid(p), e)
    print(f'  {sum(map(len, A.values())):,} people in your file, {len(rows):,} after the first-3 rule, at {len(named):,} companies. {len(OWN):,} of them have an email.', flush=True)

    # 3 and 4: live LinkedIn profiles, and for people without one a search by name and Google
    LI = profiles([s for p in P for s in p['li']], W('li.jsonl'))
    FI = find(P, C, LI, W('find.jsonl'))
    LI = profiles([s for p in P for s in p['li']] + [x[0].lower() for f in FI.values() for x in f.get('li') or [] if x[0]], W('li.jsonl'))

    # 5 to 8: the verdict for each person
    J = judge(P, C, LI, FI, KN, W('works.jsonl'))
    TI = title_check(J, C, which, W('titles.jsonl'))
    FK = believable(J, C, TI, work)
    ST = {}
    for r in J:
        if r['works'] == 'unclear':
            s, t = 'unconfirmed', None
        elif r['works'] in ('left', 'never'):
            s, t = {'left': 'left', 'never': 'wrong company'}[r['works']], None
        else:
            (t, q), ok, top = best(r, C, TI)
            s = 'right' if ok and r['id'] not in FK else 'not believable' if ok else 'wrong title' if t else 'unconfirmed'
        ST[r['id']] = dict(s=s, title=t)
    st = lambda p: ST.get(pid(p), {}).get('s', 'unconfirmed')

    # 9: your email for each right person, checked by BounceBan. Deliverable and risky count as working
    BB = bounceban({OWN[pid(p)] for p in P if st(p) in OKS and pid(p) in OWN}, W('bb.json'))
    ok = lambda e: bool(e) and BB.get(e, {}).get('r') in ('deliverable', 'risky')

    # 10: coverage
    right = {p['domain'] for p in P if st(p) == 'right'}; reach = {p['domain'] for p in P if st(p) in OKS and ok(OWN.get(pid(p)))}
    em = [OWN[pid(p)] for p in P if st(p) in OKS and OWN.get(pid(p)) in BB]; bounce = pc(sum(BB[e]['r'] == 'undeliverable' for e in em), len(em)) if em else None
    with open(W('people.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['company website', 'name', 'job title you gave', 'verdict', 'job held at the company', 'your email', 'email check'])
        for p in sorted(P, key=lambda p: p['domain']):
            e = OWN.get(pid(p), ''); w.writerow([p['domain'], p['names'][0], p['tools'].get(TOOL, ''), st(p), ST.get(pid(p), {}).get('title') or '', e, BB.get(e, {}).get('r', '') if e else ''])
    with open(W('results-by-company.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['company website', 'niche', 'size', 'named anyone', 'right person named', 'reached'])
        w.writerows([d, c['niche'], c['size'], int(d in named), int(d in right), int(d in reach)] for d, c in sorted(C.items()))
    n = len(C); B = beside(which, set(C), reach); verdicts = collections.Counter(st(p) for p in P)
    json.dump(dict(search=which, companies_searched=n, anyone_named=len(named), right_person_named=len(right), companies_reached=len(reach), coverage_percent=pc(len(reach), n),
                   emails_that_bounce_percent=bounce, people_checked=len(P), verdicts=dict(verdicts)), open(W('summary.json'), 'w'), indent=1)
    print(f'\nYour tool, {which} search, {n:,} companies')
    print(f'  named anyone                {len(named):>6,}')
    print(f'  right person named          {len(right):>6,}')
    print(f'  reached (coverage)          {len(reach):>6,}   {pc(len(reach), n)}%')
    print(f'  emails that bounce          {"" if bounce is None else str(bounce) + "%":>6}')
    print('  people: ' + ', '.join(f'{k} {v:,}' for k, v in verdicts.most_common()))
    print(f'\nBeside each tool in the test, on the same {n:,} companies' + (' (a sample, so the percents differ from the published ones)' if '--first' in opt else '') + ':')
    print(f'  {"tool":20}{"its coverage":>13}{"yours":>8}{"both":>7}{"only yours":>12}{"only it":>9}   chance the gap is luck')
    for cov, t, k, mine, both, me, it, p in B:
        print(f'  {t:20}{cov:>12}%{mine:>7}%{both:>7}{me:>12}{it:>9}   {p:.3f}' + ('   tied' if p >= 0.05 else ''))
    print(f'\nA gap is a tie when the last number is 0.05 or more. Per company: {os.path.relpath(W("results-by-company.csv"), ROOT)}. Per person: {os.path.relpath(W("people.csv"), ROOT)} (names and emails: keep it private).')


if __name__ == '__main__':
    main(sys.argv[1:])
