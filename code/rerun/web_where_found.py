# Where each company email was found on the company's own website: the exact page, how we found it, and the date.
# Only emails we found on a public page are listed. An email a tool returned that we did not find on the website is that tool's paid data and is left out.
# A shared inbox (info@, office@ ...) is shown in full. Any other address could be a person's, so its name part is masked; the page link still shows where it is.
# Reads the private check files (web/onsite.json, web/onsite_cache.sqlite, web/deep*.json) and makes no web request.
#   cd private/rerun/run && python3 ../../../code/rerun/web_where_found.py   -> data/rerun/website-emails-where-found.csv
import json, os, re, csv, sqlite3, collections
MASK = True                     # False shows every address in full
FOUND_ON = '2026-12-19'         # every check ran that day (the cache and both crawl files were written between 06:21 and 10:03 local time)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'rerun', 'website-emails-where-found.csv')
W = json.load(open('web/emails_by_tool.json')); R = json.load(open('web/onsite.json')); B = json.load(open('check/bb.json')); D = json.load(open('web/deep.json'))
if os.path.exists('web/deep_localpipe.json'):
    for d, r in json.load(open('web/deep_localpipe.json')).items():
        D.setdefault(d, {'found': {}})['found'].update(r['found'])
db = sqlite3.connect('web/onsite_cache.sqlite')


def get(k):
    r = db.execute('SELECT j FROM c WHERE k=?', (k,)).fetchone()
    return json.loads(r[0]) if r else None


norm = lambda u: (lambda x: (x[4:] if x.startswith('www.') else x).rstrip('/'))(u.lower().split('://', 1)[-1].split('#')[0])
has = lambda t, e: e in t.lower().replace('%40', '@').replace(' [at] ', '@').replace('(at)', '@').replace('[at]', '@')
PG = re.compile(r'contact|about|team|staff|people|location|leadership|our-|meet|directory|office|connect|reach|support', re.I)


def subpages(d):   # the same pages web_onsite.py read for this company
    h = get('p|' + norm('https://' + d + '/')) or {}
    ls = [u for u in h.get('links') or [] if d.lower().replace('www.', '') in u.lower() and PG.search(u.split('://', 1)[-1].split('/', 1)[-1] if '/' in u.split('://', 1)[-1] else '') and not re.search(r'\.(pdf|jpg|png|zip)$', u, re.I)]
    ls = sorted(dict.fromkeys(ls), key=lambda u: (0 if re.search('contact', u, re.I) else 1, len(u)))[:5]
    return ls or ['https://' + d + '/contact', 'https://' + d + '/contact-us', 'https://' + d + '/about']


# a shared inbox: every part of the name before the @ is a word for a desk, a team or a job to be done. Short words that could be a person's initials or surname (ap, it, law ...) are left out on purpose.
ROLE = set('''info information sales office contact contactus hello support admin administrator administration service services help helpdesk team mail mailbox inquiries inquiry enquiries enquiry customerservice customersupport
customercare customer customers care booking bookings appointments appointment schedule scheduling frontdesk front desk reception marketing hr jobs careers career billing accounts accounting accountspayable accountsreceivable
payables receivables invoices invoice orders order general press media welcome estimates estimate estimating quotes quote dispatch parts rentals rental leasing events event reservations membership
members store shop web webmaster website online staff ask questions feedback news newsletter legal privacy compliance intake newclients newclient clients client patients newpatients referrals
recruiting recruitment talent investor investors partners partnerships operations ops payroll purchasing procurement claims maintenance management property properties residents tenants applications apply resumes resume hiring
employment connect getintouch communications comms social digital tech techsupport security abuse postmaster noreply donotreply notifications warranty returns shipping logistics wholesale dealers distribution training education
design creative studio production projects bids safety quality engineering solutions demo success usa commercial residential corporate hq headquarters group company firm practice clinic dental
lawoffice realestate insurance travel tours tickets donations giving volunteer accessibility investorrelations relations backoffice sustainability scholarship scholarships dpo legalnotices notices finance kontakt mediarelations wecare concierge
publicrelations optout hostmaster email socialmedia servicedesk'''.split())


def kind(d, e):
    name, dom = e.rsplit('@', 1)
    parts = [p for p in re.split(r'[._+\-0-9]+', name) if p]
    if parts and all(p in ROLE for p in parts):
        return 'shared inbox'
    return 'other address'


def shown(e, k):
    if not MASK or k == 'shared inbox':
        return e
    name, dom = e.rsplit('@', 1)
    return name[:1] + '***@' + dom


tools = collections.defaultdict(list)
for t in W:
    for d in W[t]:
        for e in W[t][d]:
            tools[d, e].append(t)
rows = []; c = collections.Counter(); need = []
for (d, e), ts in sorted(tools.items()):
    r = R[d + '|' + e]; deep = (D.get(d) or {}).get('found', {}).get(e)
    if not (r['site'] or r['snip'] or deep):
        c['not found on the website, left out'] += 1; continue
    g = get('g|' + d + '|' + e) or []; url = how = None
    if r['site']:
        pages = ['https://' + d + '/'] + subpages(d) + [o['link'] for o in g[:2] if o.get('link')]
        url = next((u for u in pages if has((get('p|' + norm(u)) or {}).get('t', ''), e)), None); how = 'in the text of the page'
    if not url and r['snip']:
        url = next((o['link'] for o in g if e in o['s'].lower() and o.get('link')), None); how = 'Google shows it on this page'
    if not url and deep:
        url = deep['url']; how = {'page': 'in the code of the page', 'page, encoded': 'in the code of the page, encoded', 'script': 'in a script the page loads', 'hidden by Cloudflare': 'behind Cloudflare’s email protection on the page'}[deep['how']]
    if url and 'google.com/goto' in url:   # Google gave a redirect link in place of the page's own address: use its second answer (web_goto_fix.py) if that shows the email
        g2 = get('g2|' + d + '|' + e)
        if g2 is None:
            need.append([d, e])
        url = next((o['link'] for o in g2 or [] if e in o['s'].lower() and o.get('link') and 'google.com/goto' not in o['link']), None)
        how = 'Google shows it on this page' if url else ('Google shows it on the company’s website' if how.startswith('Google') else 'in the text of a page Google pointed to') + ', but Google gave a redirect link, so the page address was not kept'
    if not url:
        c['found, page address not kept'] += 1; url = ''
    k = kind(d, e); c[k] += 1; c['how: ' + how] += 1
    rows.append([d, shown(e, k), k, '; '.join(ts), url, how, FOUND_ON, (B.get(e) or {}).get('r', 'not checked')])
with open(OUT, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['company website', 'email', 'kind of address', 'tools that returned it', 'found at', 'how it was found', 'date found', 'BounceBan result'])
    w.writerows(rows)
json.dump(need, open('web/need_second_answer.json', 'w'))   # private: the emails web_goto_fix.py should ask Google about once more
print(len(rows), 'emails listed |', dict(c), '| waiting for a second Google answer:', len(need))
