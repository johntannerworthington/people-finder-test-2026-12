# Rules for this test

Written on December 18, 2026, before any tool was called. We make ListMiner, one of the tools in this test.

On December 19 we edited this file so it reads on its own: a background section was taken out, and lines that pointed to files outside this repo now point to files in it. No rule was changed.

## The companies

1,000 US companies, in `data/rerun/companies.csv`.

- **400 local businesses:** 100 each of heating and air, dentists, law firms and property managers. All from Google Maps.
- **396 nationwide companies:** 66 each of software, agencies, manufacturing, staffing, finance and logistics. From Google Maps and Google Search.
- **204 big companies,** over 1,000 staff: 68 each from Google Maps, Google Search and Apollo.

How they were picked:

- Google Maps and Google Search results from 20 cities, plus LinkedIn company pages found through Google Search.
- Apollo's free company lookup for big US companies: page 3 of its results for 1,001 to 10,000 staff, and page 3 for over 10,000.
- Staff size is read from the company's LinkedIn page as Google shows it. For companies from Apollo it is the size range we searched Apollo for.
- An AI model checked each candidate: is it one company's own website, is it in the niche, is its head office in the US. A second model looked at the picked companies for foreign, closed, government and wrong-website cases. Each flag was checked again, and only flags that held up removed a company.
- The 1,000 were then drawn at random with a fixed seed. The scripts are in `code/build_list/`.

Apollo is scored only on the 932 companies that did not come from Apollo. GetLeads was not used as a source.

The search for sales and marketing leaders uses 400 of these companies: 100 drawn at random, with a fixed seed, from each of 51–200, 201–1,000, 1,001–10,000 and over 10,000 staff.

## What every tool gets

- One run. No tool is run a second time, ListMiner included. A failed request (timeout, 429, 5xx) is retried up to 7 times.
- ListMiner is not changed between the writing of these rules and the end of the run.
- The company website and the company name. ListMiner and Openmart take both in one request. For a tool whose search has a company-name filter, the website search runs first, and when it gives fewer than 3 people the same search runs once more by company name. People from the website search come first, then people from the name search. That is the same result as always running both, at lower cost.
- Name search: Leadsforge, Dropleads, Hunter, Crustdata, Data Legion, ContactOut, LeadMagic, Lusha, Icypeas, Prospeo, LeadOcean, QuickEnrich, AI Ark, GetLeads. Website only, because the search has no company-name filter: Apollo, Descovo, Fiber AI, CompanyEnrich, Crawl4AI, Findymail, Ocean.io, Blitz. Wiza takes only the name.
- The job titles and words to leave out are in `code/rerun/run/titles.py`, and in `code/rerun/run/sales/titles.py` for sales and marketing leaders, in that order.
- 3 people per company. Where a tool cannot be asked for 3, the first 3 in the order it gave them. No tool's people are re-ordered by us, ListMiner's included.
- A second number is published next to the main one: the same score when we pick the 3 from everything a tool returned, by where the title sits in our title list, the same rule for every tool.
- Each tool's default settings.

## How a tool is scored

A company counts as reached when the tool named a right person there and gave a working email for that person.

- **Right person:** works at the company now, in a job we asked for. Checked blind to which tool gave the name (`code/rerun/run/check/`).
- **Email:** the tool's own. If the search did not return one, we ask the tool's own email lookup. No shared email finder.
- **Working:** BounceBan checks every tool's emails the same way. Deliverable and risky count as good.

## Website emails: a separate table

Some tools also return emails found on the company's website, like info@ or office@. These are not a named person, so they do not count in the main score. For every tool that offers them, a second table shows the companies where the tool gave any working email, person or website. An email on the website that belongs to a named decision maker counts in the main score like any other.

## Cost

Each tool's price from its own website: the cheapest plan a customer can buy without talking to sales that covers this run. ListMiner at the price on its website on the day the page is published.

## Left out

- **People Data Labs:** about $0.54 per company.
- **LocalPipe:** its owner closed our account.

## Limits

- We make ListMiner and we designed this test.
- LinkedIn is one of the main checks, which helps tools built on LinkedIn data, ListMiner included.
- Most tools are reached through Treg or Clay, not on their own keys. GetLeads, QuickEnrich, AI Ark, Blitz and ListMiner run on their own keys. A reseller could answer differently from the tool's own API.
- Each nationwide niche has 66 companies and each local niche 100. A gap of a few points inside one niche can be luck.

Whatever comes out is published, including where ListMiner is not first.
