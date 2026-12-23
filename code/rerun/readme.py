# The README of this repo, built from data/rerun/site.json so that every number in it matches the data.
#   python3 code/rerun/readme.py   -> README.md      (run it after site_data.py)
import json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
S = json.load(open(os.path.join(ROOT, 'data', 'rerun', 'site.json')))
A = S['about']; OWN = S['rankings']['owners']['rows']; SAL = S['rankings']['sales']['rows']; COMB = S['rankings']['combined']['rows']
LM = A['we_make']; PICK = S['who_leads_each_need']; NF = S['where_listminer_is_not_first']; EM = S['company_emails']['rows']
RULES = os.path.exists(os.path.join(ROOT, 'docs', 'rerun-rules.md'))
SUP = {1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹'}


def usd(x, approx=False):
    if x is None:
        return 'Not listed'
    s = f'${x:,.2f}'
    return ('about ' if approx else '') + (s[:-3] if s.endswith('.00') else s)


def names(L):
    return ', '.join(L[:-1]) + ' and ' + L[-1] if len(L) > 1 else L[0]


def tool(r):
    t = f"**{r['tool']}**" if r.get('our_product') else r['tool']
    return t + (' ' + SUP[r['footnote']] if r.get('footnote') else '')


def ranking(rows):
    out = ['| Place | Tool | Coverage | Companies reached | Emails that bounce | Cost for 1,000 companies | Cost for 100,000 companies |', '|---|---|---|---|---|---|---|']; place = None
    for r in rows:
        place = place if r['same_coverage_as_row_above'] else r['rank']   # equal coverage shares a place
        b = '' if r['emails_that_bounce_percent'] is None else f"{r['emails_that_bounce_percent']}%"
        out.append(f"| {place} | {tool(r)} | {r['coverage_percent']}% | {r['companies_reached']:,} of {r['companies_searched']:,} | {b} | "
                   f"{usd(r['cost_for_1000_companies_usd'], r['cost_is_approximate'])} | {usd(r['cost_for_100000_companies_usd'], r['cost_is_approximate'])} |")
    return '\n'.join(out)


def combined(rows):
    out = ['| Place | Tool | Coverage | Owners | Sales and marketing | Cost for 1,000 companies | Cost for 100,000 companies |', '|---|---|---|---|---|---|---|']
    place = None; last = None
    for r in rows:
        place = place if r['coverage_percent'] == last else r['rank']; last = r['coverage_percent']   # equal coverage shares a place
        out.append(f"| {place} | {tool(r)} | {r['coverage_percent']}% | {r['owners_coverage_percent']}% | {r['sales_coverage_percent']}% | "
                   f"{usd(r['cost_for_1000_companies_usd'], r['cost_is_approximate'])} | {usd(r['cost_for_100000_companies_usd'], r['cost_is_approximate'])} |")
    return '\n'.join(out)


def tied_line(p):
    T = p['tied_at_the_top']
    if len(T) == 1:
        return f"{T[0]['tool']} is first, and no tool is tied with it."
    return f"{names([r['tool'] for r in T])} are tied at the top: the test cannot tell them apart."


def needs():
    out = ['| Kind of company | Companies | Tied at the top: coverage, and cost for 1,000 companies | Next |', '|---|---|---|---|']
    for p in PICK[2:]:
        top = '<br>'.join(f"{'**' + r['tool'] + '**' if r['our_product'] else r['tool']} {r['coverage_percent']}%, {usd(r['cost_for_1000_companies_usd'], r['cost_is_approximate'])}" for r in p['tied_at_the_top'])
        nxt = ', '.join(f"{r['tool']} {r['coverage_percent']}%" for r in p['next_after_the_tie'])
        out.append(f"| {p['need']} | {p['companies']} | {top} | {nxt} |")
    return '\n'.join(out)


def emails():
    out = ['| Place | Tool | Companies with a working email that is on the website | Emails returned | Of those, found on the website | Companies with a working company email from any source | Emails that bounce | Cost for 1,000 companies |', '|---|---|---|---|---|---|---|---|']
    for r in EM:
        out.append(f"| {r['rank']} | {tool(r)} | {r['companies_with_a_working_email_that_is_on_the_website']} of {r['companies_searched']:,} | {r['emails_returned']:,} | {r['percent_found_on_the_website']}% | "
                   f"{r['companies_with_a_working_company_email_from_any_source']} | {r['emails_that_bounce_percent']}% | {usd(r['cost_for_1000_companies_usd'], r['cost_is_approximate'])} |")
    return '\n'.join(out)


comb_tied = [r['tool'] for r in COMB if r['tied_with_first']]
comb_line = (f"{COMB[0]['tool']} is first, and no tool is tied with it." if not comb_tied else f"{COMB[0]['tool']} has the highest number. Tied with it: {names(comb_tied)}.")
em_tied = [r['tool'] for r in EM if r['rank'] == 1 or r['tied_with_first']]
most_any = max(EM, key=lambda r: r['companies_with_a_working_company_email_from_any_source'])
other = NF['other']
not_first = '\n'.join(f"- {x['where']}: {x['first']} {x['first_percent']}%, ListMiner {x['listminer_percent']}%." for x in NF['by_niche_and_size'])
foot = '\n'.join(f"{SUP[f['number']] + ' ' if f['number'] else ''}{f['text']}" + '\n' for f in S['footnotes'])
how = '\n\n'.join(f"**{h['heading']}.** {h['text']}" for h in S['how_we_tested'])
SPARE = 'See spare_people for each tool.'
assert sum(SPARE in m for m in S['keep_in_mind']) == 1, 'the spare-people line in keep_in_mind changed: check the README wording'
mind = '\n'.join('- ' + m.replace(SPARE, 'See `data/rerun/owners-spare-people.csv` and `sales-spare-people.csv` for each tool.') for m in S['keep_in_mind'])
changes = '\n'.join('- ' + c for c in S['changes_from_the_rules']['changes'])
unscored = S['tools_without_an_email_score']

README = f"""# People finder test

You have a company's website and the job titles you want. Which tool gives you the right person, with an email that works? On {A['tested_on']} we gave {A['tools_in_all']} tools the same {A['companies']:,} US companies. We took the first 3 people each tool named at each company, checked that each one holds that job there now, and ran the tool's own emails for the right ones through one email checker.

**{A['say_wherever_a_ranking_is_shown']}** Its results are here beside everyone else's, including where it is not first.

**Have a tool of your own?** The companies and job titles every tool was given, the title matches, and a script that scores your tool by the same steps are in this repo. See [Test your own tool](docs/test-your-own-tool.md).

## What we measured

**Coverage** is {A['coverage_means'][0].lower() + A['coverage_means'][1:]}

Each tool was searched twice: for owners and top executives ({S['rankings']['owners']['job_titles']}) at all {A['companies']:,} companies, and for sales and marketing leaders ({S['rankings']['sales']['job_titles']}) at {A['companies_in_the_sales_and_marketing_search']} of them. {A['tools_with_a_score']} tools have a coverage score. {names([r['tool'] for r in unscored])} were searched too, but we have no emails for them (see "Left out" under How we tested).

**Cost** is what the search would cost at the tool's own list price, on the cheapest plan (or plan plus top-up) you can buy without talking to sales that covers that many companies in one month. "Not listed" means there is no such plan or its price is not published.

Two tools are **tied** when a paired test on the same companies cannot separate them at the usual 5% level. Every tool ran once, so a gap of a few points is often a tie.

## Results

### Both searches combined

{S['rankings']['combined']['how']}

{combined(COMB)}

{comb_line}

### Owners and top executives

{S['rankings']['owners']['companies']:,} companies.

{ranking(OWN)}

{tied_line(PICK[0])}

### Sales and marketing leaders

{S['rankings']['sales']['companies']} companies with more than 50 staff, 100 from each size band.

{ranking(SAL)}

{tied_line(PICK[1])}

### By kind of company

From the owners search.

{needs()}

The costs in this table are for the whole owners search, not for that kind of company alone.

### Where ListMiner is not first

{not_first}
- Emails that bounce: {len(other['tools_with_fewer_bounced_emails'])} tools have fewer than ListMiner's {other['listminer_emails_that_bounce_percent']}% in the owners search ({names(other['tools_with_fewer_bounced_emails'])}).
- Cost: {names([r['tool'] for r in other['tools_that_cost_less_for_1000_companies']])} cost less than ListMiner for 1,000 companies. For 100,000 companies {len(other['tools_that_cost_less_for_100000_companies'])} tools cost less: {names([r['tool'] for r in other['tools_that_cost_less_for_100000_companies']])}.

A niche has 66 or 100 companies, so a gap of a few points inside one can be luck.

### Company emails

{S['company_emails']['what']} These emails do not count in coverage.

{emails()}

{(names(em_tied) + ' are tied at the top of this table.') if len(em_tied) > 1 else (em_tied[0] + ' is first in this table.')} {most_any['tool']} found the most working company emails from any source ({most_any['companies_with_a_working_company_email_from_any_source']}). `data/rerun/website-emails-where-found.csv` has the page where each email was found.

### Footnotes

{foot}
## How we tested

{how}

## Keep in mind

{mind}
""" + (f"""
## Where the run did not follow the rules

{S['changes_from_the_rules']['what'].replace('(docs/rerun-rules.md)', '(`docs/rerun-rules.md`)')}

{changes}
""" if RULES else '') + f"""
## What is in this repo

| File | What it holds |
|---|---|
| `data/rerun/site.json` | Everything the results page shows, in one file |
| `data/rerun/owners-ranking.csv`, `sales-ranking.csv`, `combined-ranking.csv` | The rankings |
| `data/rerun/owners-by-niche.csv`, `owners-by-size.csv`, `owners-by-group.csv`, and the same three for sales | Coverage by niche, by company size and by kind of company |
| `data/rerun/owners-results-by-company.csv`, `sales-results-by-company.csv` | Every tool at every company |
| `data/rerun/pricing.csv`, `sales-pricing.csv` | The plan, price and pricing page behind each cost |
| `data/rerun/pricing-usage.csv`, `sales-pricing-usage.csv` | What each tool was billed on in our run |
| `data/rerun/website-emails-on-site.csv`, `website-emails.csv`, `website-email-kinds.csv`, `website-email-prices.csv` | The company email table |
| `data/rerun/website-emails-where-found.csv` | Each company email we found on a public page: the exact page, how we found it, and the date |
| `data/rerun/owners-spare-people.csv`, `sales-spare-people.csv` | What tools gained from returning more than 3 people |
| `data/rerun/lookup-fixes.csv` | What our own lookup fixes changed for each tool |
| `data/rerun/openmart-two-routes.json` | Openmart through Clay and on its own API, on the same companies |
| `data/rerun/owners-people-named-only.csv`, `sales-people-named-only.csv` | The two tools without an email score |
| `data/rerun/owners-summary.json`, `sales-summary.json` | Companies searched and reached for each tool, as JSON |
| `data/rerun/owners-notes.json`, `sales-notes.json` | Email lookups a tool answered late or never, and which Openmart route is in the ranking |
| `data/rerun/tool-websites.csv` | Each tool's website |
| `data/rerun/companies.csv` | The {A['companies']:,} companies, with niche, size and where each came from |
| `data/rerun/owners-input.csv`, `sales-input.csv`, and the same two as `.json` | What every tool was given: each company with the job titles to search for and the words that rule a title out |
| `data/rerun/owners-job-titles.csv`, `sales-job-titles.csv` | The job titles and ruled-out words for each niche |
| `data/rerun/owners-title-matches.csv`, `sales-title-matches.csv` | The job titles the check judged, and whether each counted as a job we asked for |
| `data/rerun/company-linkedin-pages.csv` | The LinkedIn pages the name check took as each company's own |
| `docs/test-your-own-tool.md` | How to run a tool of your own on the same companies and score it by the same steps |
""" + ("| `docs/rerun-rules.md` | The rules, written before any tool was called |\n" if RULES else '') + f"""| `AGENTS.md` | Where to find each number, for an AI agent writing about this test |
| `code/` | The scripts |

The people each tool named, and their emails, are not in this repo. `website-emails-where-found.csv` lists company emails that are on public web pages, with the page. A shared inbox like info@ is shown in full. Any address that could be a person's is masked to its first letter.

## The scripts

- `code/build_list/` picked the companies.
- `code/rerun/run/` called each tool, checked the names, and looked up and checked the emails. They are the scripts we ran. We took out a few comments and one file path that pointed outside the repo. They ran from a working folder three levels below the top of the repo. That folder holds the raw answers, so it is not here.
- `code/rerun/` builds the tables in `data/rerun/`.
- `code/your_tool/` runs and scores a tool of your own: `example_run.py` and `check.py`. They were written on December 23, 2026, after the test, from the scripts above. `docs/test-your-own-tool.md` says how to use them.

Because the raw answers are not here, the tables cannot be rebuilt from the repo alone. To run the test yourself you need the keys named in `.env.example`, a Clay account for the tools we reached through Clay (our Clay workflow file is not included), and [Claude Code](https://claude.com/claude-code) signed in, because the name check asks it to read the evidence. To score one tool of your own you need less: see `docs/test-your-own-tool.md`.

Each script says in its first lines what it does. The order was:

1. Search every tool: `tools.py`, with `lm_api.py` for ListMiner, `lp.py` and `lp_titles.py` for LocalPipe, `om_api.py` for Openmart's own API and `clay/run.py` for the tools reached through Clay.
2. Take the first 3 people per tool and company, and make one row per person: `people.py`, `persons.py`.
3. Check each person without knowing which tool named them: `check/li2.py`, `persons_links.py`, `check/find.py`, `check/judge.py`, `check/title_ok.py`, `check/believable.py`, `check/status.py`.
4. Get each tool's own email for its right people: `own_saved.py`, `own_find.py`, `own_direct.py`, `clay/run_own.py`, `own_findymail.py`.
5. Check every email with BounceBan: `own_score.py`.
6. Build the tables: `code/rerun/reach.py`, then `spares.py`, `pricing_usage.py`, `pricing.py`, the `web_*.py` scripts for company emails, and `site_data.py`. `inputs.py` and `title_matches.py` write the input files and the title match files.

`code/rerun/run/sales/` has the job titles and the title check for the sales and marketing search.

Expect close numbers, not identical ones. Every tool's data changes daily, and the name checks are made by an AI model. To compare your run with ours line by line, use the two `results-by-company` files.
"""

open(os.path.join(ROOT, 'README.md'), 'w').write(README)
print('README.md', len(README.split('\n')), 'lines')
