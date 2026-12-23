# Test your own tool

You have a people finder of your own and want to know where it would sit in this test. This page gives you what every tool in the test was given, and a script that scores your answers by the same steps.

We make ListMiner, one of the tools ranked in this test.

There are three steps:

1. Take the input: the companies, and the job titles to search for at each one.
2. Run your tool on it and save the people it returns.
3. Run `code/your_tool/check.py` on that file. It prints your coverage, and your tool beside every tool in the test on the same companies.

## 1. The input

| File | What it holds |
|---|---|
| `data/rerun/owners-input.csv`, `owners-input.json` | The owners and top executives search: 1,000 companies |
| `data/rerun/sales-input.csv`, `sales-input.json` | The sales and marketing leaders search: 400 of those companies |
| `data/rerun/owners-job-titles.csv`, `sales-job-titles.csv` | The job titles and ruled-out words for each niche, on one page |
| `data/rerun/companies.csv` | More about each company: size, kind of company, where we found it, its LinkedIn page |

The CSV and the JSON hold the same rows. Each row is one company:

| Column | What it is |
|---|---|
| company website | The company's website, like `example.com`. Every tool got this. |
| company name | The company's name. Every tool that can search by name got this too. |
| niche | One of 11 kinds of company. The job titles for owners depend on it. |
| job titles | The titles to search for, in the order every tool got them. In the CSV they are split by `; `. |
| words that rule a title out | Words to leave out, sent to every tool that has a field for it. |

The rows are in random order, so the first 100 rows are a fair sample if you don't want to run all of them.

What every tool in the test got, and what to give yours:

- The website and the company name of one company at a time. A tool that takes both in one request got both. A tool with a separate search by company name got the website first, and the name in a second search when the website gave fewer than 3 people.
- The job titles for that company, and the ruled-out words if the tool has a field for them.
- A request for 3 people. Some tools were asked for 10.
- Its default settings, and one run. No tool was run a second time to get a better score.

## 2. Run your tool

Save the people your tool returns in a CSV file with these columns, one row per person, in the order your API returned them:

```
company website,name,job title,linkedin,email
example.com,Jane Doe,Owner,https://www.linkedin.com/in/janedoe,jane@example.com
example.com,John Roe,President,,
```

- `company website` and `name` are needed. Leave the others empty when your tool does not give them.
- `email` is your tool's own email for that person. If your email lookup is a second call, make it for each person you return.
- Give the LinkedIn link when you have one. It is the first thing the check reads.
- You may return more than 3 people per company. Only the first 3 are scored (see the rules below).

`code/your_tool/example_run.py` does this for you. Fill in one function, `find_people()`, with a call to your API, then:

```
python3 code/your_tool/example_run.py owners my-answers.csv
python3 code/your_tool/example_run.py sales my-sales-answers.csv
```

Add `--first 100` to search only the first 100 companies.

## 3. Score it

```
python3 code/your_tool/check.py owners my-answers.csv
python3 code/your_tool/check.py sales my-sales-answers.csv
```

If you searched only the first 100 companies, add `--first 100` here too.

It needs four things. The first three go in a file named `.env` at the top of the repo (copy `.env.example`):

| What | Why | About how much |
|---|---|---|
| `TREG_TOKEN`, from [treg.to](https://treg.to) | Live LinkedIn profiles, and a LinkedIn search for people with no link | A trial run of ours cost $0.12 for 18 people. At that rate 2,000 people cost about $13. |
| `SERPER_API_KEY`, from [serper.dev](https://serper.dev) | Google, for people with no LinkedIn profile | Up to a few thousand searches |
| `BOUNCEBAN_API_KEY`, from [bounceban.com](https://bounceban.com) | Checks every email of a right person | One check per email |
| [Claude Code](https://claude.com/claude-code), signed in | Reads the evidence and says whether the person works there, and whether the title counts | About 100 calls for 1,000 companies, each with up to 25 people to read |

These are the services the test used. If you want to use others, the four functions that call them are at the top of `check.py`: `treg()`, `serper()`, `ask()` and `bounceban()`.

The script saves its work as it goes, in `private/your-tool/`. If it stops, run the same command again. It carries on where it stopped and pays for nothing twice.

At the end it prints your numbers, and one line for each tool in the test. This is what it prints for ListMiner's own answers from the test (three of the 27 lines shown):

```
Your tool, owners search, 1,000 companies
  named anyone                   824
  right person named             742
  reached (coverage)             665   66.5%
  emails that bounce            1.1%

Beside each tool in the test, on the same 1,000 companies:
  tool                 its coverage   yours   both  only yours  only it   chance the gap is luck
  Openmart                    66.4%   66.5%    574          91       90   1.000   tied
  Surfe                       55.4%   66.5%    516         149       38   0.000
  Lusha                       50.4%   66.5%    455         210       49   0.000
```

"Both" is the number of companies both tools reached. A gap is a tie when the last number is 0.05 or more. That is the rule the test used.

It also writes two files in its working folder: `results-by-company.csv`, with one row per company in the same form as `data/rerun/owners-results-by-company.csv`, and `people.csv`, with the verdict for each person.

## How a company is scored

A company counts as reached when your tool named a right person there and gave a working email for that person. Coverage is the percent of the companies you searched that were reached.

1. **The first 3 people.** We take your people in the order you gave them. We drop anyone with no name, anyone named twice, and anyone whose job title has a ruled-out word. The first 3 left are scored. A title is dropped when one of its words starts with a ruled-out word, so "product" drops "Product Owner" and also "Production Manager".
2. **Works there today.** We read the person's live LinkedIn profile. A current job on the company's own LinkedIn page, under a name that looks like the company, is a yes. Anything else is read by an AI model, which says: works there, left, never worked there, or unclear. When a person has no LinkedIn link, or the link no longer opens, we search LinkedIn for their name and the company. If that finds no profile, the model reads the company's website and Google.
3. **Holds a job we asked for.** We check the title the person holds at the company on that profile or website. It is not the title your tool returned. One matching title is enough. See "The title matches" below.
4. **Believable.** Anyone can write "Owner" of a large company on LinkedIn. For companies with more than 50 staff, a person who claims to own or run the whole company is compared with what Google says about who runs it. A claim that is not believable does not count as a right person named. It still counts as reached when your email for that person works.
5. **A working email.** BounceBan checks your email for each right person. "Deliverable" and "risky" count as working. A masked email, like `j***@example.com`, does not count.

The scripts behind each step are in `code/rerun/run/`, and `check.py` names the one each of its steps was taken from. The wording of the AI model's instructions is read from those scripts when `check.py` runs, so it is the wording the test used.

## The title matches

| File | What it holds |
|---|---|
| `data/rerun/owners-title-matches.csv` | 5,128 job titles from the owners search: 1,823 that counted and 3,305 that did not |
| `data/rerun/sales-title-matches.csv` | 3,231 job titles from the sales and marketing search: 1,912 that counted and 1,319 that did not |

Each row is a job title that a person in the test held, the niche of their company, and whether the title counted as a job we asked for. The owners file has one more column: whether the title claims to run the whole company, which is what step 4 looks at. Titles are in lower case.

An AI model judged each title once per niche, without knowing which tool had named the person. Its instructions are in `code/rerun/run/check/title_ok.py` for owners, and `code/rerun/run/sales/check/title_ok.py` for sales and marketing. In short:

- **Owners search.** The same job in other words counts: co-owner, owner/operator, President & CEO, a regional or division president. So do a dentist where "Dentist" was asked for, and a shareholder or member at a law firm where "Partner" was asked for. A vice president does not count when only "President" was asked for. Someone who supports the role, like a chief of staff, does not count. Neither does the word used in another sense, like "product owner".
- **Sales and marketing search.** People who lead sales or marketing count: a VP, head, director or chief, for the company or for a region. A manager, representative or account executive does not count. Neither does sales operations or sales enablement without leading the team.

`check.py` looks up each title in these files first. A title that is not there is judged by the model with the same instructions.

The files do not have every title we judged. 850 of the 5,978 owner titles and 505 of the 3,736 sales and marketing titles are left out. A title is free text, and some hold a person's name, a phone number or a web address. We kept a title only when every word in it is an ordinary word. That also leaves out some harmless titles with a typing mistake, a company name or a word in another language. The rule is in `code/rerun/title_matches.py`.

## What will differ from our run

Expect a close number, not the same one.

- **The date.** The test ran on December 18 and 19, 2026. People change jobs and emails stop working, so the same answers score a little lower later.
- **The AI model.** It does not always give the same answer twice on a close call.
- **LinkedIn links.** In the test, a person named by several tools was checked once, with every LinkedIn link any of those tools gave. Your run has only your own links.
- **Later tools.** When a tool was added to the test late, people who already had a verdict kept it. Your run judges everyone fresh.
- **Believable claims at small companies.** The test also checked them at companies where 4 or more people, from all tools together, claimed to run the company. Your run cannot see the other tools' people. This changes "right person named" for a few companies. It does not change coverage.

To see how close the script is, we put the saved answers of six tools from the test through `check.py`, with the evidence saved during the test. It gave the published number of companies reached, or a number within 3 of it:

| Tool and search | Published | `check.py` |
|---|---|---|
| ListMiner, owners | 667 | 665 |
| Lusha, owners | 504 | 504 |
| Fiber AI, owners | 550 | 549 |
| Hunter, owners | 368 | 367 |
| QuickEnrich, owners | 448 | 445 |
| ListMiner, sales and marketing | 251 | 249 |
| Lusha, sales and marketing | 258 | 258 |
| Descovo, sales and marketing | 249 | 248 |

For ListMiner we looked at each of the 6 companies that differ. Three are the "later tools" point above. The other three are people whom several tools named, where the test read another tool's record of the person.

We also ran it live on December 23, 2026, on 8 companies with ListMiner's answers. It agreed with the test at 7 of them. At the eighth, the model read the person's LinkedIn profile and gave a different answer from the one it gave in the test.

## Keep in mind

- In the test every tool ran once, on companies picked before any tool was called. The companies are public now. A score from a tool that was tuned on this list is not the same thing.
- 68 of the companies came from Apollo, and Apollo was scored only on the other 932. If your tool is built on Apollo's data, do the same: the `source` column in `data/rerun/companies.csv` says which they are.
- The companies are all in the US, and 40% are local businesses.
- Your answers file and the working folder hold people's names and emails. Keep them out of any public repo. `private/` is in `.gitignore` for that reason. This repo has no people's names or emails in it.

## The other files

| File | What it holds |
|---|---|
| `data/rerun/company-linkedin-pages.csv` | The LinkedIn pages the check takes as each company's own (step 2) |
| `data/rerun/owners-results-by-company.csv`, `sales-results-by-company.csv` | Every tool in the test at every company, to compare with yours |
| `code/rerun/inputs.py`, `code/rerun/title_matches.py` | The scripts that made the input files and the title match files |
