# People finder test

You have a company's website and the job titles you want. Which tool gives you the right person, with an email that works? On December 18 and 19, 2026 we gave 29 tools the same 1,000 US companies. We took the first 3 people each tool named at each company, checked that each one holds that job there now, and ran the tool's own emails for the right ones through one email checker.

**We make ListMiner, one of the tools ranked here.** Its results are here beside everyone else's, including where it is not first.

**Have a tool of your own?** The companies and job titles every tool was given, the title matches, and a script that scores your tool by the same steps are in this repo. See [Test your own tool](docs/test-your-own-tool.md).

## What we measured

**Coverage** is the percent of companies where the tool named a right person (works there now, in a job we asked for) and itself gave an email for that person that works.

Each tool was searched twice: for owners and top executives (such as Owner, CEO and President) at all 1,000 companies, and for sales and marketing leaders (such as VP of Sales, Director of Marketing and Chief Revenue Officer) at 400 of them. 27 tools have a coverage score. Ocean.io and Crustdata were searched too, but we have no emails for them (see "Left out" under How we tested).

**Cost** is what the search would cost at the tool's own list price, on the cheapest plan (or plan plus top-up) you can buy without talking to sales that covers that many companies in one month. "Not listed" means there is no such plan or its price is not published.

Two tools are **tied** when a paired test on the same companies cannot separate them at the usual 5% level. Every tool ran once, so a gap of a few points is often a tie.

## Results

### Both searches combined

The average of a tool’s two coverage percentages, so each search counts the same. Only tools in both searches. Cost is the average of the two searches’ costs.

| Place | Tool | Coverage | Owners | Sales and marketing | Cost for 1,000 companies | Cost for 100,000 companies |
|---|---|---|---|---|---|---|
| 1 | **ListMiner** | 64.7% | 66.7% | 62.8% | $31.97 | $3,196.75 |
| 2 | Fiber AI | 58.9% | 55.0% | 62.8% | $300 | Not listed |
| 3 | Descovo | 58.4% | 54.6% | 62.3% | $99 | $4,990 |
| 4 | Lusha | 57.5% | 50.4% | 64.5% | about $283.65 | Not listed |
| 5 | Surfe ³ | 55.6% | 55.4% | 55.8% | about $102 | about $4,803 |
| 6 | Openmart ² | 53.2% | 66.4% | 40.0% | $149 | Not listed |
| 7 | Clay people search ⁴ | 53.0% | 53.4% | 52.5% | about $185 | about $9,769 |
| 8 | Apollo ¹ | 52.5% | 53.4% | 51.5% | about $65 | Not listed |
| 9 | Data Legion | 50.2% | 47.9% | 52.5% | $52.10 | $5,210 |
| 10 | Leadsforge | 49.4% | 48.7% | 50.0% | $49 | Not listed |
| 11 | ContactOut | 48.7% | 47.6% | 49.8% | Not listed | Not listed |
| 12 | Wiza | 47.4% | 49.0% | 45.8% | about $99 | about $7,190.25 |
| 13 | QuickEnrich | 45.8% | 44.8% | 46.8% | $29 | $99 |
| 14 | AI Ark | 44.8% | 41.1% | 48.5% | about $219 | about $1,249 |
| 15 | Findymail | 43.3% | 45.3% | 41.3% | about $99 | about $999 |
| 16 | Prospeo | 43.0% | 39.8% | 46.3% | $49 | Not listed |
| 17 | Blitz | 42.8% | 39.5% | 46.0% | $99 | $99 |
| 18 | LeadMagic | 39.9% | 40.2% | 39.5% | $99 | $499 |
| 19 | Hunter | 39.7% | 36.8% | 42.5% | about $49 | Not listed |
| 20 | Dropleads | 39.2% | 40.3% | 38.0% | $29 | Not listed |
| 21 | Icypeas | 37.0% | 39.9% | 34.0% | $19 | $445 |
| 22 | Crawl4AI | 35.7% | 32.2% | 39.3% | about $10 | about $334.50 |
| 23 | Forager | 34.0% | 32.2% | 35.8% | about $50 | Not listed |
| 24 | GetLeads | 33.4% | 33.6% | 33.3% | $497 | $497 |
| 25 | LeadOcean | 29.7% | 27.6% | 31.8% | $97 | $497 |
| 26 | CompanyEnrich | 29.5% | 27.0% | 32.0% | $149 | Not listed |
| 27 | LocalPipe ⁵ | 16.0% | 29.3% | 2.8% | about $77 | about $4,232.50 |

ListMiner is first, and no tool is tied with it.

### Owners and top executives

1,000 companies.

| Place | Tool | Coverage | Companies reached | Emails that bounce | Cost for 1,000 companies | Cost for 100,000 companies |
|---|---|---|---|---|---|---|
| 1 | **ListMiner** | 66.7% | 667 of 1,000 | 1.1% | $31.96 | $3,196 |
| 2 | Openmart ² | 66.4% | 664 of 1,000 | 0.6% | $149 | Not listed |
| 3 | Surfe ³ | 55.4% | 554 of 1,000 | 2.2% | about $84 | about $4,555 |
| 4 | Fiber AI | 55.0% | 550 of 1,000 | 0.5% | $300 | Not listed |
| 5 | Descovo | 54.6% | 546 of 1,000 | 0.4% | $99 | $4,458 |
| 6 | Apollo ¹ | 53.4% | 498 of 932 | 5.8% | about $65 | Not listed |
| 6 | Clay people search ⁴ | 53.4% | 534 of 1,000 | 1.2% | about $185 | about $9,664 |
| 8 | Lusha | 50.4% | 504 of 1,000 | 5.7% | about $272.40 | Not listed |
| 9 | Wiza | 49.0% | 490 of 1,000 | 1.2% | about $99 | about $7,494 |
| 10 | Leadsforge | 48.7% | 487 of 1,000 | 20.3% | $49 | Not listed |
| 11 | Data Legion | 47.9% | 479 of 1,000 | 16.5% | $49.80 | $4,980 |
| 12 | ContactOut | 47.6% | 476 of 1,000 | 21.0% | Not listed | Not listed |
| 13 | Findymail | 45.3% | 453 of 1,000 | 0.7% | about $99 | about $999 |
| 14 | QuickEnrich | 44.8% | 448 of 1,000 | 0.4% | $29 | $99 |
| 15 | AI Ark | 41.1% | 411 of 1,000 | 8.0% | about $219 | about $1,249 |
| 16 | Dropleads | 40.3% | 403 of 1,000 | 22.7% | $29 | Not listed |
| 17 | LeadMagic | 40.2% | 402 of 1,000 | 1.9% | $99 | $499 |
| 18 | Icypeas | 39.9% | 399 of 1,000 | 0.5% | $19 | $445 |
| 19 | Prospeo | 39.8% | 398 of 1,000 | 1.0% | $49 | Not listed |
| 20 | Blitz | 39.5% | 395 of 1,000 | 3.7% | $99 | $99 |
| 21 | Hunter | 36.8% | 368 of 1,000 | 9.4% | about $49 | Not listed |
| 22 | GetLeads | 33.6% | 336 of 1,000 | 21.9% | $497 | $497 |
| 23 | Forager | 32.2% | 322 of 1,000 | 0.6% | about $50 | Not listed |
| 23 | Crawl4AI | 32.2% | 322 of 1,000 | 14.8% | about $10 | about $294 |
| 25 | LocalPipe ⁵ | 29.3% | 293 of 1,000 | 0.3% | about $97 | about $7,534 |
| 26 | LeadOcean | 27.6% | 276 of 1,000 | 14.8% | $97 | $497 |
| 27 | CompanyEnrich | 27.0% | 270 of 1,000 | 0.7% | $149 | Not listed |

ListMiner and Openmart are tied at the top: the test cannot tell them apart.

### Sales and marketing leaders

400 companies with more than 50 staff, 100 from each size band.

| Place | Tool | Coverage | Companies reached | Emails that bounce | Cost for 1,000 companies | Cost for 100,000 companies |
|---|---|---|---|---|---|---|
| 1 | Lusha | 64.5% | 258 of 400 | 10.8% | about $294.90 | Not listed |
| 2 | **ListMiner** | 62.8% | 251 of 400 | 1.7% | $31.98 | $3,197.50 |
| 2 | Fiber AI | 62.8% | 251 of 400 | 0.4% | $300 | Not listed |
| 4 | Descovo | 62.3% | 249 of 400 | 0.8% | $99 | $5,522 |
| 5 | Surfe ³ | 55.8% | 223 of 400 | 2.5% | about $120 | about $5,051 |
| 6 | Clay people search ⁴ | 52.5% | 210 of 400 | 1.6% | about $185 | about $9,874 |
| 6 | Data Legion | 52.5% | 210 of 400 | 26.1% | $54.40 | $5,440 |
| 8 | Apollo ¹ | 51.5% | 171 of 332 | 9.4% | about $65 | Not listed |
| 9 | Leadsforge | 50.0% | 200 of 400 | 22.8% | $49 | Not listed |
| 10 | ContactOut | 49.8% | 199 of 400 | 20.4% | Not listed | Not listed |
| 11 | AI Ark | 48.5% | 194 of 400 | 13.8% | about $219 | about $1,249 |
| 12 | QuickEnrich | 46.8% | 187 of 400 | 1.0% | $29 | $99 |
| 13 | Prospeo | 46.3% | 185 of 400 | 1.0% | $49 | Not listed |
| 14 | Blitz | 46.0% | 184 of 400 | 5.2% | $99 | $99 |
| 15 | Wiza | 45.8% | 183 of 400 | 0.0% | about $99 | about $6,886.50 |
| 16 | Hunter | 42.5% | 170 of 400 | 12.1% | about $49 | Not listed |
| 17 | Findymail | 41.3% | 165 of 400 | 1.2% | about $99 | about $999 |
| 18 | Openmart ² | 40.0% | 160 of 400 | 0.8% | $149 | Not listed |
| 19 | LeadMagic | 39.5% | 158 of 400 | 2.3% | $99 | $499 |
| 20 | Crawl4AI | 39.3% | 157 of 400 | 13.9% | about $10 | about $375 |
| 21 | Dropleads | 38.0% | 152 of 400 | 21.2% | $29 | Not listed |
| 22 | Forager | 35.8% | 143 of 400 | 1.4% | about $50 | Not listed |
| 23 | Icypeas | 34.0% | 136 of 400 | 2.8% | $19 | $445 |
| 24 | GetLeads | 33.3% | 133 of 400 | 22.4% | $497 | $497 |
| 25 | CompanyEnrich | 32.0% | 128 of 400 | 5.2% | $149 | Not listed |
| 26 | LeadOcean | 31.8% | 127 of 400 | 14.3% | $97 | $497 |
| 27 | LocalPipe ⁵ | 2.8% | 11 of 400 | 0.0% | about $57 | about $931 |

Lusha, ListMiner, Fiber AI and Descovo are tied at the top: the test cannot tell them apart.

### By kind of company

From the owners search.

| Kind of company | Companies | Tied at the top: coverage, and cost for 1,000 companies | Next |
|---|---|---|---|
| Local businesses | 400 | Openmart 54.3%, $149<br>**ListMiner** 50.5%, $31.96 | Apollo 38.0%, Surfe 35.5% |
| Nationwide companies in six industries | 396 | **ListMiner** 75.3%, $31.96<br>Openmart 72.5%, $149 | Surfe 66.7%, Clay people search 63.9% |
| Companies over 1,000 staff | 204 | Fiber AI 83.3%, $300<br>Descovo 82.8%, $99<br>**ListMiner** 81.9%, $31.96<br>Openmart 78.4%, $149 | Clay people search 74.0%, Surfe 72.5% |

The costs in this table are for the whole owners search, not for that kind of company alone.

### Where ListMiner is not first

- Heating and air (niche, 100 companies): Openmart 57.0%, ListMiner 45.0%.
- Dentists (niche, 100 companies): Openmart 40.0%, ListMiner 31.0%.
- Over 1,000 staff (niche, 204 companies): Fiber AI 83.3%, ListMiner 81.9%.
- Over 10,000 (company size, owners search, 102 companies): Fiber AI 90.2%, ListMiner 83.3%.
- Size unknown (company size, owners search, 236 companies): Openmart 41.9%, ListMiner 33.5%.
- 51 to 200 (company size, sales and marketing search, 100 companies): Fiber AI and Lusha 36.0%, ListMiner 35.0%.
- 201 to 1,000 (company size, sales and marketing search, 100 companies): Lusha 59.0%, ListMiner 54.0%.
- Over 10,000 (company size, sales and marketing search, 100 companies): Lusha 87.0%, ListMiner 83.0%.
- Sales and marketing leaders (400 companies): Lusha 64.5%, ListMiner 62.8%.
- Emails that bounce: 10 tools have fewer than ListMiner's 1.1% in the owners search (Openmart, Fiber AI, Descovo, Findymail, QuickEnrich, Icypeas, Prospeo, Forager, LocalPipe and CompanyEnrich).
- Cost: Crawl4AI, Icypeas, Dropleads and QuickEnrich cost less than ListMiner for 1,000 companies. For 100,000 companies 9 tools cost less: Blitz, QuickEnrich, Crawl4AI, Icypeas, GetLeads, LeadOcean, LeadMagic, Findymail and AI Ark.

A niche has 66 or 100 companies, so a gap of a few points inside one can be luck.

### Company emails

Six tools can also return a company email with no person’s name, like info@. We looked for every one of those emails on the company’s own website. These emails do not count in coverage.

| Place | Tool | Companies with a working email that is on the website | Emails returned | Of those, found on the website | Companies with a working company email from any source | Emails that bounce | Cost for 1,000 companies |
|---|---|---|---|---|---|---|---|
| 1 | **ListMiner** | 586 of 1,000 | 1,363 | 99.7% | 589 | 0.0% | $13.63 |
| 2 | Hunter | 576 of 1,000 | 3,029 | 54.3% | 666 | 13.6% | about $149 |
| 3 | Openmart | 400 of 1,000 | 905 | 44.4% | 888 | 1.9% | about $149 |
| 4 | QuickEnrich | 231 of 1,000 | 707 | 33.5% | 430 | 2.4% | about $29 |
| 5 | Icypeas | 230 of 1,000 | 898 | 30.5% | 446 | 4.1% | $19 |
| 6 | LocalPipe | 164 of 1,000 | 196 | 84.7% | 193 | 1.5% | about $57 |

ListMiner and Hunter are tied at the top of this table. Openmart found the most working company emails from any source (888). `data/rerun/website-emails-where-found.csv` has the page where each email was found.

### Footnotes

¹ Apollo is scored only on the companies we didn’t get from Apollo: 932 for owners and 332 for sales and marketing.

² Openmart’s owners search and its emails for owners were run through Clay, where its search takes no job titles. Its sales and marketing search was run on Openmart’s own API, which does take them. To compare the two routes we also ran 620 of the owner companies, picked at random, on Openmart’s own API with our job titles. It reached 397 of them there and 413 through Clay. The ranking shows the Clay result for all 1,000 companies.

³ Surfe’s emails were bought through Clay.

⁴ Clay’s people search has no emails of its own. Its emails are from Findymail, priced here in Clay’s own credits.

⁵ LocalPipe returns one person per search, so it was searched once per job title until it had named 3 people.

Cost: each tool’s own list price on December 19, 2026, for the cheapest plan you can buy without talking to sales that covers that many companies in a month. “Not listed” means there is no such plan or its price isn’t published.

## How we tested

**One run each.** Every tool, ListMiner included, had one run, on companies picked before any tool was called. Openmart is the one exception: see its note.

**Companies.** 1,000 US companies from Google Maps, Google Search and Apollo: 400 local businesses, 396 nationwide companies in six industries, and 204 with over 1,000 staff. The sales and marketing search used 400 of them, 100 from each size band above 50 staff.

**Which 3 people.** The first 3 people in the order the tool’s API returned them, after dropping job titles with words we ruled out, like “assistant”. We didn’t re-sort anyone’s list. Some tools were asked for 3 people and some for 10, and a tool asked for 10 has spares when a title is dropped. In the owners search that added 91 companies for Lusha, 57 for Surfe and 29 for Hunter. ListMiner gained none. Forager and CompanyEnrich were asked for 3 and had a ruled-out title among them at 299 and 227 companies, so they had the most to gain from being asked for more.

**Checking names.** An AI model read live LinkedIn profiles, company websites and Google without knowing which tool gave the name. Anyone can write “Owner” of a large company on LinkedIn, so a profile like that counts only when the tool gave a work email for the person and it doesn’t bounce. Reading answers by hand, we found profiles that LinkedIn had linked to the wrong company page being accepted. We fixed that for every tool before scoring.

**Emails.** Each tool’s own email for its own right people. Where a tool gives emails with its search answer, we used those. Where its email lookup is a separate call, we looked up one person per company at a time until one worked. BounceBan checked every email; “deliverable” and “risky” count as working.

**Our own mistakes.** On December 19 we found errors in our own code that had left some email lookups unsent or sent with the wrong details. We sent them again for every tool. In the owners search that moved 23 of the 27 tools up, by 1 to 12 companies each. ListMiner moved up by 1.

**Company emails.** ListMiner, Hunter, Icypeas and QuickEnrich return emails they read on the company’s website. Openmart and LocalPipe each have a company email lookup, which we ran on our own accounts. BounceBan checked all of them. To see whether an email is really on the website, we searched Google for it on the company’s domain and read the homepage, the contact, about and team pages, and the pages Google pointed to. For every email still not found, we crawled the company’s own site, up to 250 pages plus its sitemap and scripts, and looked for the email as text, in email links, and behind Cloudflare’s email protection. “Found” means the address is somewhere in the site’s pages or code; it doesn’t prove the address is the right one to write to.

**Cost.** At each tool’s own list price, read on its pricing page on December 19, 2026. We counted what each tool bills on in our run (people returned, emails found) and multiplied it by 100 for the larger volume. The sales and marketing search ran on 400 companies, so its usage is scaled to 1,000. The cost is the cheapest plan, or plan plus top-up, that covers the month, at full price even when credits are left over. Plans sold as “unlimited” have limits, and we used the stated limit.

**Left out.** People Data Labs was left out for cost. Two tools were searched but have no email score: Ocean.io (its email lookup needs an Ocean.io account of our own, which we did not have; the reseller we used for its search does not cover it); Crustdata (its email lookup costs about $0.60 a person; left out for cost). If every person they named had a working email, Crustdata would have 63.1% and Ocean.io would have 55.1% in the combined ranking, against 64.7% for ListMiner, so neither could have been first.

**Who made this.** We make ListMiner, one of the tools ranked here. We ran it once, through its public API, like any customer would, with no changes to it during the test. One of its requests dropped and was sent again, so up to 25 companies may have been processed twice on its side; we only ever saw one answer per company.

**When we tested.** December 18 and 19, 2026. Ocean.io’s account ran out of capacity on the 18th, so 78 of its companies were searched after midnight UTC. Forager answered 10 of its email lookups only on December 19, after its run had ended (7 for owners, 3 for sales and marketing). They are counted, and added 2 companies to its owners score.

## Keep in mind

- We make ListMiner. We chose the job titles and the mix of companies, and 40% of the companies are local businesses.
- Every tool ran once, so a gap of a few points can be luck. For owners, ListMiner and Openmart can’t be told apart. For sales and marketing leaders, Lusha, ListMiner, Fiber AI and Descovo can’t be told apart.
- ListMiner charges per result, so it costs little for 1,000 companies. For 100,000 companies, 9 tools cost less, most of them on flat plans: Blitz, QuickEnrich, Crawl4AI, Icypeas, GetLeads, LeadOcean, LeadMagic, Findymail and AI Ark.
- ListMiner’s price here is its public beta price.
- The company email table is ranked by emails we found on the company’s own website, which is where ListMiner reads them. At the top of it, ListMiner and Hunter can’t be told apart. Openmart found the most working company emails from any source.
- Tools asked for 10 people had spares when a job title was ruled out, and tools asked for 3 did not. See `data/rerun/owners-spare-people.csv` and `sales-spare-people.csv` for each tool.
- Openmart’s owners search and its emails for owners were run through Clay, where its search takes no job titles. Its sales and marketing search was run on Openmart’s own API, which does take them. To compare the two routes we also ran 620 of the owner companies, picked at random, on Openmart’s own API with our job titles. It reached 397 of them there and 413 through Clay. The ranking shows the Clay result for all 1,000 companies.

## Where the run did not follow the rules

The rules were written before any tool was called (`docs/rerun-rules.md`). This is where the run did not follow them.

- LocalPipe was listed as left out, because its owner had closed our account. Its owner let us back in during the test, so it was added on December 19.
- The rules said one run for every tool. Openmart was searched a second way (see its footnote), and on December 19 we sent some email lookups again for every tool after finding errors in our own code.
- The rules said cost would be the cheapest plan that covers this run. We show the cost for 1,000 and for 100,000 companies instead, by the same rule.
- The rules said the company email table would count any working email a tool gave. We then checked every company email against the company’s website, and the table is ranked by the ones we found there. The first count is in website-emails.csv.
- The rules promised a second score, with the 3 people picked by our own title list. It is in owners-ranking.csv and sales-ranking.csv as “reached, ranked pick”, and not on the page.
- The rules had every tool scored. Ocean.io and Crustdata have no email score (see “Left out”).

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
| `data/rerun/companies.csv` | The 1,000 companies, with niche, size and where each came from |
| `data/rerun/owners-input.csv`, `sales-input.csv`, and the same two as `.json` | What every tool was given: each company with the job titles to search for and the words that rule a title out |
| `data/rerun/owners-job-titles.csv`, `sales-job-titles.csv` | The job titles and ruled-out words for each niche |
| `data/rerun/owners-title-matches.csv`, `sales-title-matches.csv` | The job titles the check judged, and whether each counted as a job we asked for |
| `data/rerun/company-linkedin-pages.csv` | The LinkedIn pages the name check took as each company's own |
| `docs/test-your-own-tool.md` | How to run a tool of your own on the same companies and score it by the same steps |
| `docs/rerun-rules.md` | The rules, written before any tool was called |
| `AGENTS.md` | Where to find each number, for an AI agent writing about this test |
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
