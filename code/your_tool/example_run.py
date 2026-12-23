#!/usr/bin/env python3
"""Run your own people finder on the companies of this test, and save its answers in the format check.py reads.

    python3 code/your_tool/example_run.py owners my-answers.csv
    python3 code/your_tool/example_run.py sales  my-answers.csv
    python3 code/your_tool/example_run.py owners my-answers.csv --first 100     # only the first 100 companies, a fair sample

Fill in find_people() below with a call to your API. Nothing else needs to change.
A run that stops can be started again: companies already in the file are not searched twice.
"""
import csv, json, os, sys
from concurrent.futures import ThreadPoolExecutor

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'rerun')
THREADS = 5   # how many companies to search at once


def find_people(company):
    """Call your API for one company and return the people it gives, in the order it gives them.

    company is one row of data/rerun/<search>-input.json:
        company['company_website']               'example.com'
        company['company_name']                  'Example Inc.'
        company['job_titles']                    ['Owner', 'Founder', 'President', 'CEO', ...]   the titles to search for, in order
        company['words_that_rule_a_title_out']   ['associate', 'assistant', ...]                 send them if your API has a field for it

    Return a list of dicts. 'name' is needed. Leave any other key out, or empty, when your API does not give it:
        [{'name': 'Jane Doe', 'job_title': 'Owner', 'linkedin': 'https://www.linkedin.com/in/...', 'email': 'jane@example.com'}, ...]

    Ask for 3 people, or for more if you want spares: the first 3 whose title has none of the ruled-out words are the ones scored.
    If the email is a second call in your API, make it here, so that each person comes back with their email.
    """
    raise NotImplementedError('fill in find_people() in code/your_tool/example_run.py with a call to your API')


def main(argv):
    if len(argv) < 2 or argv[0] not in ('owners', 'sales'):
        raise SystemExit(__doc__)
    which, out = argv[0], argv[1]; opt = dict(zip(argv[2::2], argv[3::2]))
    companies = json.load(open(os.path.join(DATA, which + '-input.json')))
    companies = companies[:int(opt['--first'])] if '--first' in opt else companies
    done = set()
    if os.path.exists(out):
        done = {r['company website'] for r in csv.DictReader(open(out, newline=''))}
    todo = [c for c in companies if c['company_website'] not in done]
    print(f'{len(companies):,} companies, {len(done & {c["company_website"] for c in companies}):,} already in {out}, {len(todo):,} to search')
    new = not os.path.exists(out)
    with open(out, 'a', newline='') as f, ThreadPoolExecutor(THREADS) as pool:
        w = csv.writer(f)
        if new:
            w.writerow(['company website', 'name', 'job title', 'linkedin', 'email'])
        for n, (c, people) in enumerate(zip(todo, pool.map(find_people, todo)), 1):
            # A company with no people still gets a row, so that it is not searched again. check.py skips rows with no name.
            for p in people or [{}]:
                w.writerow([c['company_website'], p.get('name', ''), p.get('job_title', ''), p.get('linkedin', ''), p.get('email', '')])
            f.flush()
            if n % 50 == 0:
                print(n, 'companies searched', flush=True)
    print('saved', out)


if __name__ == '__main__':
    main(sys.argv[1:])
