# Everything the results page shows, in one file, for whoever builds the page.
# Reads only data/rerun/*.csv and *.json. No names or emails of people.
#   python3 code/rerun/site_data.py   -> data/rerun/site.json  and  data/rerun/combined-ranking.csv
# Run it after reach.py (both searches), pricing_usage.py and pricing.py (both searches).
import csv, json, math, os, re
from fractions import Fraction

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
D = os.path.join(ROOT, 'data', 'rerun')
OUR = 'ListMiner'


def table(name):
    return list(csv.reader(open(os.path.join(D, name))))


def dicts(name):
    return list(csv.DictReader(open(os.path.join(D, name))))


def num(x):
    return None if x in ('', None) else float(x)


def pct(x):
    """One decimal, halves rounded up. x is an exact fraction, so 185 of 400 gives 46.3 (Python's round() gives 46.2)."""
    return int(Fraction(x) * 10 + Fraction(1, 2)) / 10


def money(x):
    return None if x is None else round(x, 2)


# ---- each tool's website
WEB = {r['tool']: r['website'] for r in dicts('tool-websites.csv')}

FOOT = {'Apollo': 1, 'Openmart': 2, 'Surfe': 3, 'Clay people search': 4, 'LocalPipe': 5}   # which footnote a tool's name points to
_n = {w: json.load(open(os.path.join(D, w + '-notes.json'))) for w in ('owners', 'sales')}   # written by reach.py
for _t in sorted(set(_n['owners']['lookups_never_answered']) | set(_n['sales']['lookups_never_answered'])):   # a tool that left lookups unanswered gets a footnote too
    FOOT[_t] = len(FOOT) + 1


# ---- prices
def prices(name):
    if not os.path.exists(os.path.join(D, name)):
        return {}
    out = {}
    for r in table(name)[1:]:
        out[r[0]] = dict(cost_for_1000_companies_usd=num(r[3]), plan_for_1000_companies=r[2],
                         cost_for_100000_companies_usd=num(r[6]), plan_for_100000_companies=r[5],
                         cost_is_approximate=(r[8] == 'about'), what_is_billed=r[7], pricing_page=r[9], cost_note=r[10], price_read_on=r[11])
    return out


PRICE = {'owners': prices('pricing.csv'), 'sales': prices('sales-pricing.csv')}


def band(b):
    return None if b is None else 'under 3%' if b < 3 else '3% to 10%' if b < 10 else '10% or more'


def cost_fields(p, reached, searched):
    """The price fields of one row. 'per 1,000 companies reached' is the same price divided by what it got you."""
    if not p:
        return dict(cost_for_1000_companies_usd=None, cost_for_100000_companies_usd=None)
    o = dict(p)
    rate = reached / searched if searched else 0
    for k, n in (('cost_for_1000_companies_usd', 1000), ('cost_for_100000_companies_usd', 100000)):
        o[k.replace('cost_for_', 'cost_per_1000_companies_reached_when_running_').replace('_companies_usd', '_usd')] = (
            None if o[k] is None or not rate else round(1000 * o[k] / (rate * n), 2))
    return o


# ---- the two rankings
def ranking(search):
    rows = []
    for r in dicts(search + '-ranking.csv'):
        t = r['tool']; n = int(r['companies searched']); reached = int(r['reached with its own working email'])
        b = num(r['percent of its emails that bounce'])
        row = dict(tool=t, website=WEB.get(t), our_product=(t == OUR), footnote=FOOT.get(t),
                   companies_searched=n, companies_reached=reached, coverage_percent=pct(Fraction(100 * reached, n)),
                   emails_that_bounce_percent=b, bounce_band=band(b))
        row.update(cost_fields(PRICE[search].get(t), reached, n))
        rows.append(row)
    rows.sort(key=lambda x: -x['companies_reached'] / x['companies_searched'])
    for k, row in enumerate(rows, 1):
        row['rank'] = k
        row['same_coverage_as_row_above'] = k > 1 and row['coverage_percent'] == rows[k - 2]['coverage_percent']
    return rows


OWN = ranking('owners'); SAL = ranking('sales')
OX = {r['tool']: r for r in OWN}; SX = {r['tool']: r for r in SAL}
NOTES = _n


def spare(search):
    return [dict(tool=r['tool'], companies_gained_from_spare_people=int(r['companies gained from spare people']),
                 companies_where_one_of_its_first_3_had_a_ruled_out_title=int(r['companies where one of its first 3 people had a ruled-out job title']),
                 companies_where_it_returned_more_than_3_people=int(r['companies where it returned more than 3 people']),
                 most_people_returned_for_one_company=int(r['most people it returned for one company'])) for r in dicts(search + '-spare-people.csv')]


SPARE = {'owners': spare('owners'), 'sales': spare('sales')}
FIX = {w: [dict(tool=r['tool'], companies_reached_before=int(r['companies reached before our lookup fixes of December 19']), companies_reached_now=int(r['companies reached now']), change=int(r['change']),
                change_from_our_lookup_fixes=int(r['of the change, from our lookup fixes']), change_from_lookups_the_tool_answered_late=int(r['of the change, from lookups the tool answered late']))
           for r in dicts('lookup-fixes.csv') if r['search'] == w and r['change'] != ''] for w in ('owners', 'sales')}   # written by lookup_fixes.py


def avg(a, b):
    return None if a is None or b is None else round((a + b) / 2, 2)


COMB = []
for t in OX:
    if t not in SX:
        continue
    o, s = OX[t], SX[t]
    exact = (Fraction(100 * o['companies_reached'], o['companies_searched']) + Fraction(100 * s['companies_reached'], s['companies_searched'])) / 2
    COMB.append(dict(tool=t, website=WEB.get(t), our_product=(t == OUR), footnote=FOOT.get(t), _exact=exact,
                     coverage_percent=pct(exact), owners_coverage_percent=o['coverage_percent'], sales_coverage_percent=s['coverage_percent'],
                     cost_for_1000_companies_usd=avg(o.get('cost_for_1000_companies_usd'), s.get('cost_for_1000_companies_usd')),
                     cost_for_100000_companies_usd=avg(o.get('cost_for_100000_companies_usd'), s.get('cost_for_100000_companies_usd')),
                     cost_is_approximate=bool(o.get('cost_is_approximate') or s.get('cost_is_approximate'))))
COMB.sort(key=lambda x: -x['_exact'])
for k, row in enumerate(COMB, 1):
    row['rank'] = k; del row['_exact']
with open(os.path.join(D, 'combined-ranking.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['tool', 'percent reached, average of the two searches', 'owners, percent reached', 'sales and marketing, percent reached',
                'cost for 1,000 companies, average of the two searches, USD', 'cost for 100,000 companies, average of the two searches, USD'])
    for r in COMB:
        w.writerow([r['tool'], r['coverage_percent'], r['owners_coverage_percent'], r['sales_coverage_percent'],
                    '' if r['cost_for_1000_companies_usd'] is None else r['cost_for_1000_companies_usd'],
                    '' if r['cost_for_100000_companies_usd'] is None else r['cost_for_100000_companies_usd']])

# ---- company by company: who reached what (for ties, and for "all tools together")
COMPANY = {r['domain']: r for r in dicts('companies.csv')}


def by_company(search):
    R = {}
    for r in dicts(search + '-results-by-company.csv'):
        if r['reached'] != '':
            R.setdefault(r['tool'], {})[r['company website']] = int(r['reached'])
    return R


BC = {'owners': by_company('owners'), 'sales': by_company('sales')}


def paired(a, b, companies):
    """Same companies, two tools: how many only A reached, how many only B reached, and the chance of a split
    at least this lopsided if the two were really equal (exact two-sided sign test, also called McNemar's exact test)."""
    cos = [d for d in companies if d in a and d in b]
    x = sum(1 for d in cos if a[d] and not b[d]); y = sum(1 for d in cos if b[d] and not a[d]); n = x + y
    p = 1.0 if not n else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n)
    return x, y, round(p, 3)


def pick(need, search, companies, note=''):
    """The tools that lead one need. 'tied_at_the_top' holds the leader and every tool a paired test cannot separate from it at the usual 5% level."""
    R = BC[search]; rows = []
    for t, got in R.items():
        cos = [d for d in companies if d in got]
        if len(cos) < 0.9 * len(companies):   # a tool scored on only part of this group (Apollo) is left out of the card: too few shared companies to call a tie
            continue
        reached = sum(got[d] for d in cos); p = PRICE[search].get(t) or {}
        rows.append(dict(tool=t, our_product=(t == OUR), companies=len(cos), companies_reached=reached, coverage_percent=pct(Fraction(100 * reached, len(cos))),
                         cost_for_1000_companies_usd=p.get('cost_for_1000_companies_usd'), cost_for_100000_companies_usd=p.get('cost_for_100000_companies_usd'),
                         cost_is_approximate=p.get('cost_is_approximate', False), _rate=reached / len(cos)))
    rows.sort(key=lambda x: -x['_rate']); lead = rows[0]; top = []; rest = []
    for r in rows:
        if r is lead:
            r['only_it_reached'] = r['only_leader_reached'] = None; r['chance_gap_is_luck'] = None; top.append(r); continue
        x, y, p = paired(R[lead['tool']], R[r['tool']], companies)
        r['only_leader_reached'] = x; r['only_it_reached'] = y; r['chance_gap_is_luck'] = p
        (top if p >= 0.05 else rest).append(r)
    for r in rows:
        del r['_rate']

    def cheapest(k):
        c = [r for r in top if r.get(k) is not None]
        return min(c, key=lambda r: r[k])['tool'] if c else None

    return dict(need=need, search=search, companies=len(companies), most_coverage=lead['tool'], tied_at_the_top=top,
                lowest_cost_of_the_tied_for_1000_companies=cheapest('cost_for_1000_companies_usd'),
                lowest_cost_of_the_tied_for_100000_companies=cheapest('cost_for_100000_companies_usd'),
                next_after_the_tie=rest[:2], note=note)


ALL_O = list(COMPANY); ALL_S = sorted({d for got in BC['sales'].values() for d in got})


def combined_gap(a, b):
    """The combined score is the average of two percentages. Is A's lead over B there beyond chance? Paired differences company by company,
    inside each search, then a normal test on the average of the two mean differences. Returns the chance of a gap this big if the two were equal."""
    mean = []; var = []
    for search in ('owners', 'sales'):
        A, B = BC[search][a], BC[search][b]; d = [A[c] - B[c] for c in A if c in B]; n = len(d); m = sum(d) / n
        mean.append(m); var.append(sum((x - m) ** 2 for x in d) / (n - 1) / n)
    se = math.sqrt(var[0] + var[1]) / 2; z = abs((mean[0] + mean[1]) / 2) / se if se else 0
    return round(math.erfc(z / math.sqrt(2)), 3)


lead_c = COMB[0]['tool']
for row in COMB:
    row['chance_gap_to_first_is_luck'] = None if row['tool'] == lead_c else combined_gap(lead_c, row['tool'])
    row['tied_with_first'] = row['tool'] != lead_c and row['chance_gap_to_first_is_luck'] >= 0.05
GROUP = lambda g: [d for d in ALL_O if COMPANY[d]['group'] == g]
COST_NOTE = 'Costs are for the whole 1,000-company mix of this search, not for this group alone.'
PICKS = [pick('Owners and top executives', 'owners', ALL_O),
         pick('Sales and marketing leaders', 'sales', ALL_S),
         pick('Local businesses', 'owners', GROUP('Local'), COST_NOTE),
         pick('Nationwide companies in six industries', 'owners', GROUP('Nationwide'), COST_NOTE),
         pick('Companies over 1,000 staff', 'owners', GROUP('Large'), COST_NOTE)]
top10 = sorted([r for r in OWN[:10] if r['emails_that_bounce_percent'] is not None], key=lambda r: r['emails_that_bounce_percent'])
FEWEST_BOUNCES = dict(need='Fewest bounced emails among the 10 tools with the most coverage (owners search)',
                      tools=[dict(tool=r['tool'], emails_that_bounce_percent=r['emails_that_bounce_percent'], coverage_percent=r['coverage_percent']) for r in top10[:3]],
                      listminer=dict(emails_that_bounce_percent=OX[OUR]['emails_that_bounce_percent'], place_among_the_10=1 + [r['tool'] for r in top10].index(OUR)))


def together(search, companies):
    R = BC[search]; any_ = {d for d in companies if any(got.get(d) for got in R.values())}; lm = {d for d in companies if R[OUR].get(d)}
    return dict(tools=len(R), companies=len(companies), reached_by_any_tool=len(any_), reached_by_listminer=len(lm),
                reached_only_by_another_tool=len(any_ - lm), reached_by_no_tool=len(companies) - len(any_))


def beside(search, companies):
    R = BC[search]; out = []
    for r in (OWN if search == 'owners' else SAL):
        t = r['tool']
        if t == OUR:
            continue
        x, y, p = paired(R[OUR], R[t], companies); cos = [d for d in companies if d in R[t] and d in R[OUR]]
        out.append(dict(tool=t, companies_compared=len(cos), both_reached=sum(1 for d in cos if R[OUR][d] and R[t][d]), only_listminer_reached=x, only_it_reached=y,
                        reached_by_either=sum(1 for d in cos if R[OUR][d] or R[t][d]), chance_gap_is_luck=p))
    return out


# ---- by niche and by size
NICHE = {'heating and air': 'Heating and air', 'dentists': 'Dentists', 'law firms': 'Law firms', 'property managers': 'Property managers', 'software': 'Software',
         'agencies': 'Agencies', 'manufacturing': 'Manufacturing', 'staffing': 'Staffing', 'finance': 'Finance', 'logistics': 'Logistics', 'large': 'Over 1,000 staff'}
SIZE = {'1-10': '1 to 10 staff', '11-50': '11 to 50', '51-200': '51 to 200', '201-1000': '201 to 1,000', '1001-10000': '1,001 to 10,000', '10001+': 'Over 10,000', 'unknown': 'Size unknown'}
GROUPS = {'Local': 'Local businesses', 'Nationwide': 'Nationwide companies in six industries', 'Large': 'Companies over 1,000 staff'}


def heat(name, labels):
    T = table(name); cols = []
    for h in T[0][1:]:
        k, n = re.match(r'(.*) \((\d+)\)', h).groups(); cols.append(dict(key=k, label=labels.get(k, k), companies=int(n)))
    order = sorted(range(len(cols)), key=lambda i: list(labels).index(cols[i]['key']) if cols[i]['key'] in labels else 99)
    rows = [dict(tool=r[0], our_product=(r[0] == OUR), coverage_percent=[num(r[1 + i]) for i in order]) for r in T[1:]]
    cols = [cols[i] for i in order]
    for j, c in enumerate(cols):
        vals = [(r['coverage_percent'][j], r['tool']) for r in rows if r['coverage_percent'][j] is not None]; best = max(v for v, t in vals)
        top = sorted(t for v, t in vals if v == best)   # tools with the same percent share first place, and are named in alphabetical order
        c['most_coverage'] = top[0] if len(top) == 1 else ', '.join(top[:-1]) + ' and ' + top[-1]; c['most_coverage_tools'] = top; c['most_coverage_percent'] = best
        c['listminer_percent'] = next((v for v, t in vals if t == OUR), None)
        c['listminer_place'] = None if c['listminer_percent'] is None else 1 + sum(v > c['listminer_percent'] for v, t in vals)
    return dict(columns=cols, rows=rows)


H_NICHE = heat('owners-by-niche.csv', NICHE); H_SIZE_O = heat('owners-by-size.csv', SIZE); H_SIZE_S = heat('sales-by-size.csv', SIZE)
H_GROUP_O = heat('owners-by-group.csv', GROUPS); H_GROUP_S = heat('sales-by-group.csv', GROUPS)

# ---- company emails (no person's name attached)
ONS = {r[0]: r for r in table('website-emails-on-site.csv')[1:]}; WE = {r[0]: r for r in table('website-emails.csv')[1:]}
WP = {r[0]: r for r in table('website-email-prices.csv')[1:]}; KIND = dicts('website-email-kinds.csv')
EMAILS = []
for t, r in sorted(ONS.items(), key=lambda kv: -int(kv[1][4])):
    w = WE[t]; p = WP.get(t)
    EMAILS.append(dict(tool=t, website=WEB.get(t), our_product=(t == OUR), companies_searched=int(w[1]),
                       companies_with_a_working_email_that_is_on_the_website=int(r[4]), percent_of_companies=float(r[5]),
                       emails_returned=int(r[1]), emails_found_on_the_website=int(r[2]), percent_found_on_the_website=float(r[3]),
                       companies_with_a_working_company_email_from_any_source=int(w[3]), emails_that_bounce_percent=float(w[8]), bounce_band=band(float(w[8])),
                       cost_for_1000_companies_usd=num(p[2]) if p else None, plan_for_1000_companies=p[1] if p else None, cost_is_approximate=bool(p and p[3] == 'about'),
                       chance_gap_to_first_is_luck=num(r[6])))
for k, r in enumerate(EMAILS, 1):
    r['rank'] = k; r['tied_with_first'] = k > 1 and r['chance_gap_to_first_is_luck'] >= 0.05

# ---- where our own product is not first (say this on the page)
NOT_FIRST = []
for label, h in (('niche', H_NICHE), ('company size, owners search', H_SIZE_O), ('company size, sales and marketing search', H_SIZE_S)):
    for c in h['columns']:
        if OUR not in c['most_coverage_tools']:
            NOT_FIRST.append(dict(where=f"{c['label']} ({label}, {c['companies']} companies)", first=c['most_coverage'], first_percent=c['most_coverage_percent'],
                                  listminer_percent=c['listminer_percent'], listminer_place=c['listminer_place']))
if SAL[0]['tool'] != OUR:
    NOT_FIRST.append(dict(where='Sales and marketing leaders (400 companies)', first=SAL[0]['tool'], first_percent=SAL[0]['coverage_percent'],
                          listminer_percent=SX[OUR]['coverage_percent'], listminer_place=SX[OUR]['rank']))
lower_bounce = [r['tool'] for r in OWN if r['emails_that_bounce_percent'] is not None and r['emails_that_bounce_percent'] < OX[OUR]['emails_that_bounce_percent']]
cheaper = lambda k: sorted(((r[k], r['tool']) for r in OWN if r.get(k) is not None and r[k] < OX[OUR][k]))
NOT_FIRST_OTHER = dict(
    tools_with_fewer_bounced_emails=lower_bounce, listminer_emails_that_bounce_percent=OX[OUR]['emails_that_bounce_percent'],
    tools_that_cost_less_for_1000_companies=[dict(tool=t, cost_usd=c, coverage_percent=OX[t]['coverage_percent']) for c, t in cheaper('cost_for_1000_companies_usd')],
    tools_that_cost_less_for_100000_companies=[dict(tool=t, cost_usd=c, coverage_percent=OX[t]['coverage_percent']) for c, t in cheaper('cost_for_100000_companies_usd')],
    listminer_cost_usd=dict(for_1000_companies=OX[OUR]['cost_for_1000_companies_usd'], for_100000_companies=OX[OUR]['cost_for_100000_companies_usd']),
    company_emails=dict(most_working_company_emails_from_any_source=max(EMAILS, key=lambda r: r['companies_with_a_working_company_email_from_any_source'])['tool'],
                        most_emails_returned=max(EMAILS, key=lambda r: r['emails_returned'])['tool']))

_sn = {r['tool']: r for r in dicts('sales-people-named-only.csv')}; _most = 'percent, the most it could have scored'
NAMED = [dict(tool=r['tool'], website=WEB.get(r['tool']), companies_searched=int(r['companies searched']), right_person_named=int(r['right person named']),
              percent=float(r['percent']), why_no_email_score=r['why no email score'],
              most_it_could_have_scored=dict(what='Its coverage if every person it named had a working email. Its real coverage could not be higher.', owners_percent=float(r[_most]),
                                             sales_percent=float(_sn[r['tool']][_most]), combined_percent=round((float(r[_most]) + float(_sn[r['tool']][_most])) / 2, 1)))
         for r in dicts('owners-people-named-only.csv')]

groups = {g: sum(1 for d in ALL_O if COMPANY[d]['group'] == g) for g in GROUPS}
SP = {r['tool']: r for r in SPARE['owners']}
gain = sorted(SPARE['owners'], key=lambda r: -r['companies_gained_from_spare_people'])
lost = sorted([r for r in SPARE['owners'] if r['most_people_returned_for_one_company'] <= 3], key=lambda r: -r['companies_where_one_of_its_first_3_had_a_ruled_out_title'])
TWO = json.load(open(os.path.join(D, 'openmart-two-routes.json'))) if os.path.exists(os.path.join(D, 'openmart-two-routes.json')) else None   # written by openmart_routes.py
om_o, om_s = NOTES['owners'], NOTES['sales']; api_o = om_o['openmart_route'] == 'its own API'; api_s = om_s['openmart_route'] == 'its own API'
om_part = api_o and om_o['openmart_companies_searched'] < len(ALL_O)
if api_o and api_s:
    OM_NOTE = 'Openmart was first run through Clay, where its search takes no job titles. It was then run again on its own API, which does take them, and that is the result shown.'
    if om_part:
        OM_NOTE += f" Our Openmart credits ran out before the last {len(ALL_O) - om_o['openmart_companies_searched']} owner companies, so for owners it is scored on the {om_o['openmart_companies_searched']} companies it was asked about, picked at random."
elif api_s:
    OM_NOTE = 'Openmart’s owners search and its emails for owners were run through Clay, where its search takes no job titles. Its sales and marketing search was run on Openmart’s own API, which does take them.'
    if TWO:
        two = TWO
        OM_NOTE += (f" To compare the two routes we also ran {two['companies']} of the owner companies, picked at random, on Openmart’s own API with our job titles. "
                    f"It reached {two['reached_on_its_own_api']} of them there and {two['reached_through_clay']} through Clay. The ranking shows the Clay result for all {len(ALL_O):,} companies.")
else:
    OM_NOTE = 'Openmart was searched through Clay, where its search takes no job titles, so it is not in the sales and marketing search. Its emails were bought through Clay.'
owed = {t: (NOTES['owners']['lookups_never_answered'].get(t, 0), NOTES['sales']['lookups_never_answered'].get(t, 0))
        for t in set(NOTES['owners']['lookups_never_answered']) | set(NOTES['sales']['lookups_never_answered'])}
FOOTNOTES = [
    dict(number=1, tools=['Apollo'], text=f"Apollo is scored only on the companies we didn’t get from Apollo: {OX['Apollo']['companies_searched']:,} for owners and {SX['Apollo']['companies_searched']} for sales and marketing."),
    dict(number=2, tools=['Openmart'], text=OM_NOTE),
    dict(number=3, tools=['Surfe'], text='Surfe’s emails were bought through Clay.'),
    dict(number=4, tools=['Clay people search'], text='Clay’s people search has no emails of its own. Its emails are from Findymail, priced here in Clay’s own credits.'),
    dict(number=5, tools=['LocalPipe'], text='LocalPipe returns one person per search, so it was searched once per job title until it had named 3 people.')]
for t, (o, sl) in sorted(owed.items()):
    FOOTNOTES.append(dict(number=FOOT.get(t), tools=[t], text=f"{t} accepted {o} email lookups for owners and {sl} for sales and marketing and never answered them. Those companies count as not reached."))
FOOTNOTES.append(dict(number=None, tools=[], text='Cost: each tool’s own list price on December 19, 2026, for the cheapest plan you can buy without talking to sales that covers that many companies in a month. “Not listed” means there is no such plan or its price isn’t published.'))

moved = [r for r in FIX['owners'] if r['change_from_our_lookup_fixes']]; lm_fix = next((r['change_from_our_lookup_fixes'] for r in FIX['owners'] if r['tool'] == OUR), 0)
LATE = {t: (NOTES['owners'].get('lookups_answered_late', {}).get(t), NOTES['sales'].get('lookups_answered_late', {}).get(t))
        for t in sorted(set(NOTES['owners'].get('lookups_answered_late', {})) | set(NOTES['sales'].get('lookups_answered_late', {})))}
late_text = ''
for t, (o, sl) in LATE.items():
    n_o = o['lookups'] if o else 0; n_s = sl['lookups'] if sl else 0; got = (o['companies_gained'] if o else 0, sl['companies_gained'] if sl else 0)
    late_text += f" {t} answered {n_o + n_s} of its email lookups only on December 19, after its run had ended ({n_o} for owners, {n_s} for sales and marketing). They are counted"
    late_text += f", and added {got[0]} companies to its owners score{'' if not got[1] else f' and {got[1]} to its sales and marketing score'}." if any(got) else ', and changed nothing.'
named_only = '; '.join(f"{r['tool']} ({r['why_no_email_score']})" for r in NAMED)
_b = sorted(NAMED, key=lambda r: -r['most_it_could_have_scored']['combined_percent'])   # could a tool without a score have been first in the combined ranking?
could_text = ' If every person they named had a working email, ' + ' and '.join(f"{r['tool']} would have {r['most_it_could_have_scored']['combined_percent']}%" for r in _b) + f" in the combined ranking, against {COMB[0]['coverage_percent']}% for {COMB[0]['tool']}"
could_text += ', so neither could have been first.' if all(r['most_it_could_have_scored']['combined_percent'] < COMB[0]['coverage_percent'] for r in _b) else '.'
HOW = [
    dict(heading='One run each', text='Every tool, ListMiner included, had one run, on companies picked before any tool was called.' + (' Openmart is the one exception: see its note.' if api_s else '')),
    dict(heading='Companies', text=f"{len(ALL_O):,} US companies from Google Maps, Google Search and Apollo: {groups['Local']} local businesses, {groups['Nationwide']} nationwide companies in six industries, and {groups['Large']} with over 1,000 staff. The sales and marketing search used {len(ALL_S)} of them, 100 from each size band above 50 staff."),
    dict(heading='Which 3 people', text=f"The first 3 people in the order the tool’s API returned them, after dropping job titles with words we ruled out, like “assistant”. We didn’t re-sort anyone’s list. Some tools were asked for 3 people and some for 10, and a tool asked for 10 has spares when a title is dropped. In the owners search that added {gain[0]['companies_gained_from_spare_people']} companies for {gain[0]['tool']}, {gain[1]['companies_gained_from_spare_people']} for {gain[1]['tool']} and {gain[2]['companies_gained_from_spare_people']} for {gain[2]['tool']}. ListMiner gained {SP[OUR]['companies_gained_from_spare_people'] or 'none'}. {lost[0]['tool']} and {lost[1]['tool']} were asked for 3 and had a ruled-out title among them at {lost[0]['companies_where_one_of_its_first_3_had_a_ruled_out_title']} and {lost[1]['companies_where_one_of_its_first_3_had_a_ruled_out_title']} companies, so they had the most to gain from being asked for more."),
    dict(heading='Checking names', text='An AI model read live LinkedIn profiles, company websites and Google without knowing which tool gave the name. Anyone can write “Owner” of a large company on LinkedIn, so a profile like that counts only when the tool gave a work email for the person and it doesn’t bounce. Reading answers by hand, we found profiles that LinkedIn had linked to the wrong company page being accepted. We fixed that for every tool before scoring.'),
    dict(heading='Emails', text='Each tool’s own email for its own right people. Where a tool gives emails with its search answer, we used those. Where its email lookup is a separate call, we looked up one person per company at a time until one worked. BounceBan checked every email; “deliverable” and “risky” count as working.'),
    dict(heading='Our own mistakes', text=f"On December 19 we found errors in our own code that had left some email lookups unsent or sent with the wrong details. We sent them again for every tool. In the owners search that moved {len(moved)} of the {len(FIX['owners'])} tools up, by {min(r['change_from_our_lookup_fixes'] for r in moved)} to {max(r['change_from_our_lookup_fixes'] for r in moved)} companies each. ListMiner moved up by {lm_fix}."),
    dict(heading='Company emails', text='ListMiner, Hunter, Icypeas and QuickEnrich return emails they read on the company’s website. Openmart and LocalPipe each have a company email lookup, which we ran on our own accounts. BounceBan checked all of them. To see whether an email is really on the website, we searched Google for it on the company’s domain and read the homepage, the contact, about and team pages, and the pages Google pointed to. For every email still not found, we crawled the company’s own site, up to 250 pages plus its sitemap and scripts, and looked for the email as text, in email links, and behind Cloudflare’s email protection. “Found” means the address is somewhere in the site’s pages or code; it doesn’t prove the address is the right one to write to.'),
    dict(heading='Cost', text='At each tool’s own list price, read on its pricing page on December 19, 2026. We counted what each tool bills on in our run (people returned, emails found) and multiplied it by 100 for the larger volume. The sales and marketing search ran on 400 companies, so its usage is scaled to 1,000. The cost is the cheapest plan, or plan plus top-up, that covers the month, at full price even when credits are left over. Plans sold as “unlimited” have limits, and we used the stated limit.'),
    dict(heading='Left out', text=f"People Data Labs was left out for cost. Two tools were searched but have no email score: {named_only}." + could_text),
    dict(heading='Who made this', text='We make ListMiner, one of the tools ranked here. We ran it once, through its public API, like any customer would, with no changes to it during the test. One of its requests dropped and was sent again, so up to 25 companies may have been processed twice on its side; we only ever saw one answer per company.'),
    dict(heading='When we tested', text='December 18 and 19, 2026. Ocean.io’s account ran out of capacity on the 18th, so 78 of its companies were searched after midnight UTC.' + late_text)]

# docs/rerun-rules.md was written before any tool was called. Where the run did not follow it:
CHANGES = [
    'LocalPipe was listed as left out, because its owner had closed our account. Its owner let us back in during the test, so it was added on December 19.',
    'The rules said one run for every tool. Openmart was searched a second way (see its footnote), and on December 19 we sent some email lookups again for every tool after finding errors in our own code.',
    'The rules said cost would be the cheapest plan that covers this run. We show the cost for 1,000 and for 100,000 companies instead, by the same rule.',
    'The rules said the company email table would count any working email a tool gave. We then checked every company email against the company’s website, and the table is ranked by the ones we found there. The first count is in website-emails.csv.',
    'The rules promised a second score, with the 3 people picked by our own title list. It is in owners-ranking.csv and sales-ranking.csv as “reached, ranked pick”, and not on the page.',
    'The rules had every tool scored. %s have no email score (see “Left out”).' % ' and '.join(r['tool'] for r in NAMED)]
flat = NOT_FIRST_OTHER['tools_that_cost_less_for_100000_companies']
lead_o = PICKS[0]['tied_at_the_top']; lead_s = PICKS[1]['tied_at_the_top']
names = lambda L: ', '.join(L[:-1]) + ' and ' + L[-1] if len(L) > 1 else L[0]
MIND = [
    'We make ListMiner. We chose the job titles and the mix of companies, and %d%% of the companies are local businesses.' % round(100 * groups['Local'] / len(ALL_O)),
    'Every tool ran once, so a gap of a few points can be luck. For owners, %s can’t be told apart. For sales and marketing leaders, %s can’t be told apart.' % (names([r['tool'] for r in lead_o]), names([r['tool'] for r in lead_s])),
    'ListMiner charges per result, so it costs little for 1,000 companies. For 100,000 companies, %d tools cost less, most of them on flat plans: %s.' % (len(flat), names([r['tool'] for r in flat])),
    'ListMiner’s price here is its public beta price.',
    'The company email table is ranked by emails we found on the company’s own website, which is where ListMiner reads them. %s%s found the most working company emails from any source.' % (
        ('At the top of it, %s can’t be told apart. ' % names([r['tool'] for r in EMAILS if r['rank'] == 1 or r['tied_with_first']])) if any(r['tied_with_first'] for r in EMAILS) else '',
        NOT_FIRST_OTHER['company_emails']['most_working_company_emails_from_any_source']),
    'Tools asked for 10 people had spares when a job title was ruled out, and tools asked for 3 did not. See spare_people for each tool.',
    OM_NOTE]
SITE = dict(
    about=dict(
        what='Results of the people finder test, for the results page. Every number on the page should come from this file.',
        tested_on='December 18 and 19, 2026', prices_read_on='2026-12-19', built_by='code/rerun/site_data.py from data/rerun/*.csv',
        we_make=OUR, say_wherever_a_ranking_is_shown='We make ListMiner, one of the tools ranked here.',
        tools_with_a_score=len(OWN), tools_searched_but_without_an_email_score=len(NAMED), tools_in_all=len(OWN) + len(NAMED),
        companies=len(ALL_O), companies_by_group={GROUPS[g]: n for g, n in groups.items()}, companies_in_the_sales_and_marketing_search=len(ALL_S),
        coverage_means='The percent of companies where the tool named a right person (works there now, in a job we asked for) and itself gave an email for that person that works.',
        cost_means='What the search would cost at the tool’s own list price, on the cheapest plan (or plan plus top-up) you can buy without talking to sales that covers that many companies in one month, at full price even when credits are left over. null means there is no such plan or its price is not published: show it as "Not listed".',
        tied_means='Two tools are tied when a paired test on the same companies cannot separate them at the usual 5% level (chance_gap_is_luck is 0.05 or more).'),
    rankings=dict(
        owners=dict(title='Owners and top executives', companies=len(ALL_O), job_titles='such as Owner, CEO and President', rows=OWN),
        sales=dict(title='Sales and marketing leaders', companies=len(ALL_S), job_titles='such as VP of Sales, Director of Marketing and Chief Revenue Officer',
                   who='400 companies with more than 50 staff, 100 from each size band', not_in_this_search=[] if 'Openmart' in SX else ['Openmart (searched through Clay, where its search takes no job titles)'], rows=SAL),
        combined=dict(title='All combined', how='The average of a tool’s two coverage percentages, so each search counts the same. Only tools in both searches. Cost is the average of the two searches’ costs.', rows=COMB)),
    podiums=dict(owners=OWN[:3], sales=SAL[:3], combined=COMB[:3]),
    who_leads_each_need=PICKS, fewest_bounces=FEWEST_BOUNCES,
    all_tools_together=dict(owners=together('owners', ALL_O), sales=together('sales', ALL_S)),
    listminer_beside_each_tool=dict(owners=beside('owners', ALL_O), sales=beside('sales', ALL_S)),
    where_listminer_is_not_first=dict(by_niche_and_size=NOT_FIRST, other=NOT_FIRST_OTHER),
    company_emails=dict(what='Six tools can also return a company email with no person’s name, like info@. We looked for every one of those emails on the company’s own website.',
                        ranked_by='companies_with_a_working_email_that_is_on_the_website', rows=EMAILS,
                        kinds_of_address=[{k: (int(v) if k != 'tool' else v) for k, v in r.items()} for r in KIND]),
    coverage_by_niche=dict(search='owners', **H_NICHE), coverage_by_company_size=dict(owners=H_SIZE_O, sales=H_SIZE_S), coverage_by_group=dict(owners=H_GROUP_O, sales=H_GROUP_S),
    tools_without_an_email_score=NAMED,
    footnotes=FOOTNOTES, how_we_tested=HOW, keep_in_mind=MIND,
    changes_from_the_rules=dict(what='The rules were written before any tool was called (docs/rerun-rules.md). This is where the run did not follow them.', changes=CHANGES),
    openmart_two_routes=TWO,
    spare_people=dict(what='Some tools were asked for 3 people per company and some for 10. A tool asked for 10 has spare people: when one of its first 3 has a job title we ruled out, the next person takes the place. A tool asked for 3 has none.', owners=SPARE['owners'], sales=SPARE['sales']),
    our_lookup_fixes=dict(what='On December 19 we found errors in our own code that had left some email lookups unsent or sent with the wrong details. We sent them again for every tool. These are the companies each tool reached before and after. Where a tool answered some lookups late, that part of the change is shown apart.', owners=FIX['owners'], sales=FIX['sales']),
    lookups_answered_late={t: dict(owners=o, sales=sl) for t, (o, sl) in LATE.items()})

json.dump(SITE, open(os.path.join(D, 'site.json'), 'w'), indent=1, ensure_ascii=False)
print('site.json', os.path.getsize(os.path.join(D, 'site.json')), 'bytes |', len(OWN), 'tools with a score,', len(NAMED), 'without')
print('owners podium', [(r['tool'], r['coverage_percent'], r.get('cost_for_1000_companies_usd')) for r in OWN[:3]])
print('sales podium ', [(r['tool'], r['coverage_percent'], r.get('cost_for_1000_companies_usd')) for r in SAL[:3]])
print('combined     ', [(r['tool'], r['coverage_percent'], r.get('cost_for_1000_companies_usd'), r['chance_gap_to_first_is_luck']) for r in COMB[:5]])
for p in PICKS:
    print(p['need'], '| tied at the top:', [(r['tool'], r['coverage_percent'], r['chance_gap_is_luck']) for r in p['tied_at_the_top']], '| cheapest of them:', p['lowest_cost_of_the_tied_for_1000_companies'], '/', p['lowest_cost_of_the_tied_for_100000_companies'])
print('together', SITE['all_tools_together'])
missing = [r['tool'] for r in OWN if not r.get('website')]
if missing:
    print('NO WEBSITE FOR', missing)
