# What a search would cost on each tool's own price list (not a reseller's), for 1,000 and for 100,000 companies in a month.
#   python3 code/rerun/pricing.py owners   -> data/rerun/pricing.csv         (usage: data/rerun/pricing-usage.csv)
#   python3 code/rerun/pricing.py sales    -> data/rerun/sales-pricing.csv   (usage: data/rerun/sales-pricing-usage.csv)
# Usage = what the tool bills on, counted from our run (code/rerun/pricing_usage.py). The sales search ran on 400 companies,
# so its usage is scaled to 1,000. 100,000 companies = that usage times 100.
# Cost = the cheapest plan, or plan plus top-up, a customer can buy without talking to sales that covers the month. Full price, even when credits are left over.
# Prices were read from each tool's own pricing page on 2026-12-19.
import csv,os,math,sys
SEARCH=sys.argv[1] if len(sys.argv)>1 else 'owners'; assert SEARCH in('owners','sales'); PRE='' if SEARCH=='owners' else 'sales-'
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','data','rerun')
U={r['tool key']:{k:float(v or 0) for k,v in r.items() if k!='tool key'} for r in csv.DictReader(open(os.path.join(D,PRE+'pricing-usage.csv')))}
RK={r['tool']:r for r in csv.DictReader(open(os.path.join(D,SEARCH+'-ranking.csv')))}
import json
NP=os.path.join(D,SEARCH+'-notes.json'); NOTE=json.load(open(NP)) if os.path.exists(NP) else {}
N=max(int(r['companies searched']) for r in RK.values()); K=1000/N   # companies in this run, and the factor that takes its usage to 1,000 companies
def ladder(plans,extra=None):   # plans: [(name, price, credits)]; extra: $ per credit on top of a plan, if sold
    def f(c):
        best=None
        for n,p,k in plans:
            if k>=c: cand=(p,n)
            elif extra: cand=(p+extra*math.ceil((c-k)/1000)*1000,f'{n} plus top-up')
            else: continue
            if not best or cand[0]<best[0]: best=cand
        return best or (None,'No self-serve plan is big enough')
    return f
S='sure'; A='about'
def clay(c):   # c = data credits; actions = c/2. Launch plan, monthly billing: an action tier plus a data-credit tier
    act=ladder([('15K actions',60,15000),('40K actions',150,40000),('60K actions',200,60000),('100K actions',290,100000),('200K actions',540,200000)])(c/2)
    if c<=50000: d=ladder([('2.5K data credits',125,2500),('6K data credits',290,6000),('10K data credits',460,10000),('20K data credits',880,20000),('50K data credits',2125,50000)])(c)
    elif c<=250000: d=(2125+(c-50000)*2125/50000*1.3,'50K data credits plus top-ups')   # top-ups: up to 4x the monthly credits, 30% premium
    else: return (None,'No self-serve plan is big enough')
    return (round(act[0]+d[0]),'Launch: '+act[1]+', '+d[1])
T={  # name: (key, credits(u), cost(credits), what a credit is, how sure, page, note)
'ListMiner':('listminer',lambda u:u['emails found']*2+u['generic inbox emails'],lambda c:(round(c*0.01,2),'Pay per result, no plan'),'$0.02 per person with an email, $0.01 per generic inbox',S,'https://listminer.com/',''),
'Openmart':('openmart',lambda u:u['emails found']*3,ladder([('Starter',149,5000),('Pro',299,10000)]),'names free, 3 credits per owner email',S,'https://www.openmart.com/pricing',''),
'Fiber AI':('fiber',lambda u:u['people returned']+u['emails found']*2,ladder([('Prospector',300,15000),('Growth',900,50000),('Enterprise',2400,150000)]),'1 credit per person returned, 2 per work email found',S,'https://www.fiber.ai/pricing',''),
'Descovo':('descovo',lambda u:u['people returned']+u['emails found']*2,ladder([('Starter',99,5000),('Pro',279,15000),('Growth',829,50000)],extra=0.019),'1 credit per person returned, 2 per work email found; top-ups $19 per 1,000',S,'https://descovo.com/pricing',''),
'Surfe':('surfe',lambda u:u['emails found'],lambda c:(lambda e,p,n:(round(p+max(0,e)*0.0565*1.26+0.0,0) if e<=0 else round(p+math.ceil(e/500)*28.13*1.26,0),n))(c-(150 if c<=4000 else 1000),49 if c<=4000 else 89,('Essential' if c<=4000 else 'Pro')+' plus one-off credit packs'),'search included; 1 credit per work email found; 150 emails in Essential, 1,000 in Pro; 500-credit packs at 28.13 euros',A,'https://www.surfe.com/pricing','Packs are priced in euros; converted at Surfe’s own dollar-to-euro plan ratio'),
'Clay people search':('clay',lambda u:u['emails found']*2,clay,'search costs nothing; each email found is 2 data credits and 1 action on Clay’s own Findymail account; monthly billing',A,'https://www.clay.com/pricing','Our run used our own Findymail key; this is what a customer paying in Clay credits would pay. Above 50,000 data credits a month the rest is priced as top-ups at Clay’s 30% premium'),
'Apollo':('apollo',lambda u:u['emails found'],ladder([('Basic, 1 seat',65,2500),('Professional, 1 seat',99,4000),('Professional, 2 seats',198,8000),('Organization, 3 seats',447,18000)]),'search free, 1 credit per email',A,'https://www.apollo.io/pricing','Plan prices are not in the page text we could read; taken from a November 2026 review quoting the page'),
'Lusha':('lusha',lambda u:u['searches']+u['emails found'],ladder([('Pro, %s credits'%format(k,','),p,k) for k,p in [(600,69.9),(800,92.4),(1000,114.9),(1200,137.4),(1400,159.9),(1600,182.4),(1800,204.9),(2000,227.4),(2200,249.9),(2400,272.4),(2600,294.9),(2800,317.4),(3000,339.9),(3200,362.4)]]+[('Premium, %s credits'%format(k,','),p,k) for k,p in [(3400,399.9),(5000,549.9),(6000,643.65),(10000,977.4)]]),'1 credit per API search call, 1 per email; monthly billing',A,'https://www.lusha.com/pricing/','Entry prices are on Lusha’s page; the credit-slider steps are from December 2026 guides that list the slider'),
'Leadsforge':('leadsforge',lambda u:u['emails found'],lambda c:ladder([('Essential',49,2000)])(c) if c<=2000 else (None,'The price above 2,000 credits is on a slider we could not read'),'search free, 1 credit per email',S,'https://www.getleadsforge.ai/pricing',''),
'Wiza':('wiza',lambda u:u['emails found'],lambda c:min([(49+max(0,c-100)*0.15,'Starter plus extra emails'),(99+max(0,c-500)*0.15,'Email plan plus extra emails')]),'1 credit per valid email; monthly plans, $0.15 per extra email',A,'https://wiza.co/pricing','This is the web app. API access is on the Team plan, priced by sales. The yearly “unlimited” plan is capped at 2,500 exports a month'),
'Data Legion':('datalegion',lambda u:u['people returned']+u['emails found']*5,lambda c:(max(10,round(c*0.01,2)),'Prepaid credits, no plan'),'$0.01 per person returned, $0.05 per record with contact data',S,'https://www.datalegion.ai/pricing',''),
'ContactOut':('contactout',lambda u:u['emails found'],lambda c:(None,'API price is by sales only'),'',S,'https://contactout.com/pricing','Its self-serve “unlimited” plans are capped at 2,000 email credits a month'),
'Findymail':('findymail',lambda u:u['emails found'],ladder([('Starter',99,5000),('Pro',249,15000),('Team',399,25000),('Scale',999,100000)]),'1 finder credit per email found; search price not published',A,'https://www.findymail.com/pricing',''),
'QuickEnrich':('quickenrich',lambda u:u['emails found'],ladder([('Starter',29,6000),('Growth',99,200000)]),'1 credit per contact with an email',S,'https://quickenrich.io/pricing',''),
'AI Ark':('aiark',lambda u:u['people returned']+u['emails found'],ladder([('Builder',219,60000),('Scale',1249,450000)]),'Builder is the cheapest plan with API access; credits per record assumed 1 per person and 1 per email',A,'https://ai-ark.com/pricing',''),
'Icypeas':('icypeas',lambda u:u['people returned']*0.02+u['emails found'],ladder([('Basic',19,1000),('Premium',39,4000),('Advanced',89,10000),('Hypergrowth 20k',178,20000),('Hypergrowth 30k',267,30000),('Hypergrowth 50k',445,50000),('Hypergrowth 100k',499,100000),('Hypergrowth 200k',998,200000),('Hypergrowth 500k',2245.5,500000),('Hypergrowth 1M',3992,1000000)]),'0.02 credit per person returned, 1 per email found',S,'https://www.icypeas.com/pricing',''),
'Dropleads':('dropleads',lambda u:u['people returned']*0.2+u['emails found']-u['emails found by second route']+u['lookups by second route']*0.2,ladder([('Starter',29,2000),('Growth',49,6000),('Professional',99,16000)]),'0.2 credit per person returned, 1 per email found',S,'https://www.dropleads.io/',''),
'LeadMagic':('leadmagic',lambda u:u['people returned']+u['emails found']+u['emails found by second route']*4,lambda c:ladder([('Essential',99,5000),('Growth',249,20000),('Professional (search not metered)',499,10**9)])(c),'1 credit per person returned, 1 per email found (5 when found from the profile link); search is not metered on Professional',S,'https://leadmagic.io/docs/v1/credits',''),
'Blitz':('blitz',lambda u:u['people returned']+u['emails found'],ladder([('Start',99,200000),('Grow',249,1000000)]),'flat price; fair use of 200,000 records a month',S,'https://blitz-api.ai/pricing',''),
'Prospeo':('prospeo',lambda u:u['emails found'],ladder([('Starter',49,2000),('Growth',99,5000),('Pro',249,15000)]),'search free, 1 credit per email found',S,'https://prospeo.io/pricing',''),
'Hunter':('hunter',lambda u:u['emails found'],ladder([('Starter',49,2000),('Growth',149,10000),('Scale',299,25000)]),'1 credit per email found',A,'https://hunter.io/pricing','Hunter bills a domain search per 10 emails returned, so this may overstate it'),
'GetLeads':('getleads',lambda u:u['people returned'],ladder([('Unlimited',497,6000000)]),'flat price',S,'https://www.getleads.io/pricing',''),
'Forager':('forager',lambda u:u['email lookups']*1+u['emails found']*5,ladder([('Starter',50,3750),('Growth',100,8250),('Pro',250,22500)]),'1 credit per person search or enrichment, 5 per email found',A,'https://forager.ai/pricing','Searched through Clay, so the search count is taken as one per person looked up'),
'Crawl4AI':('crawl4ai',lambda u:u['run cost, micro-dollars']/1e6/0.001,ladder([('Starter',10,10000),('Builder',99,125000)],extra=0.001),'$0.001 per credit; credits are what the run was charged, about 3 per company',A,'https://crawl4ai.com/pricing','Credits per company are worked back from what the run cost'),
'LeadOcean':('leadocean',lambda u:u['people returned']+u['email lookups'],ladder([('Solo',97,200000),('Agency',497,25000000)]),'flat price; 50,000 enrichments a week on Solo',S,'https://leadocean.io/pricing',''),
'CompanyEnrich':('companyenrich',lambda u:u['people returned']*2+u['emails found']*10,ladder([('Starter',49,5000),('Pro',149,50000),('Scale',549,500000)]),'2 credits per person returned, 10 per email found',S,'https://companyenrich.com/pricing',''),
'LocalPipe':('localpipe',lambda u:u['emails found (all searches)']*2+u['business emails found'],lambda c:(lambda L:L if L[0] else (round(max(97,c/2*0.015+U['localpipe']['names found (all searches)']*(c/(U['localpipe']['emails found (all searches)']*2+U['localpipe']['business emails found']))*0.005),0),'Usage-Based ($97 a month plus usage)'))(ladder([('Starter',57,5000),('Growth',97,10000),('Pro',157,20000)])(c)),'names free, 2 credits per owner email found, 1 per business email',A,'https://localpipe.io/pricing','One search per job title, so the same person is often found more than once'),
}
rows=[]
for name,(k,cr,cost,unit,sure,page,note) in T.items():
    if name not in RK: continue   # not in this search (Openmart takes no job titles, so it has no sales search)
    u=U.get(k,{}); u={x:u.get(x,0) for x in next(iter(U.values()))}; c1=cr(u)*(1000/NOTE['openmart_companies_searched'] if k=='openmart' and NOTE.get('openmart_route')=='its own API' else K); c100=c1*100; a=cost(c1); b=cost(c100)   # every tool was searched on all the companies of the run, except Openmart on its own API when its credits ran out
    rows.append([name,round(c1),a[1],'' if a[0] is None else a[0],round(c100),b[1],'' if b[0] is None else b[0],unit,sure,page,note,'2026-12-19'])
with open(os.path.join(D,PRE+'pricing.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['tool','units billed for 1,000 companies','plan at 1,000 companies a month','price at 1,000, USD','units billed for 100,000 companies','plan at 100,000 companies a month','price at 100,000, USD','what is billed','how sure','pricing page','note','read on']); w.writerows(rows)
print(SEARCH,'| companies in the run',N,'| tool, units for 1,000, price for 1,000 | price for 100,000 | plans')
for r in rows: print(r[0].ljust(19),str(r[1]).rjust(6),str(r[3]).rjust(8),'|',str(r[6]).rjust(8),'|',r[2][:30],'|',r[5][:36])
missing=[t for t in RK if t not in T]
if missing: print('NO PRICE ENTRY FOR',missing)
