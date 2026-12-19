# step 1: candidates from Google Maps and Google Search (Serper). New cities; nothing here looks at any tool in the test.
import json,random,collections,sys
from serp import many
CITY=['Houston, Texas','Miami, Florida','San Diego, California','Austin, Texas','Orlando, Florida','St. Louis, Missouri','Pittsburgh, Pennsylvania','Cincinnati, Ohio','Cleveland, Ohio','Indianapolis, Indiana','Milwaukee, Wisconsin','Raleigh, North Carolina','Richmond, Virginia','Sacramento, California','San Antonio, Texas','Las Vegas, Nevada','Oklahoma City, Oklahoma','Louisville, Kentucky','Baltimore, Maryland','Albuquerque, New Mexico']
STATE=['New York','California','Texas','Illinois','Georgia','Ohio','Pennsylvania','North Carolina','Michigan','New Jersey','Virginia','Washington','Arizona','Massachusetts','Tennessee','Indiana','Missouri','Maryland','Wisconsin','Colorado','Minnesota','Florida','Utah','Oregon','Connecticut','Kentucky','Oklahoma','Iowa','Nebraska','South Carolina','Alabama','Louisiana','Kansas','Nevada','Arkansas','New Hampshire','Idaho','Delaware']
LQ={'heating and air':['hvac contractor','air conditioning repair'],'dentists':['dentist','dental office'],'law firms':['law firm','attorney'],'property managers':['property management company','property manager']}
MQ={'software':['software company','saas company'],'agencies':['marketing agency','advertising agency'],'manufacturing':['manufacturer','metal fabricator'],'staffing':['staffing agency','recruiting firm'],'finance':['wealth management firm','commercial lender'],'logistics':['logistics company','freight broker']}
SQ={'software':['b2b software company','custom software development company'],'agencies':['digital marketing agency','branding agency'],'manufacturing':['contract manufacturer','industrial equipment manufacturer'],'staffing':['staffing agency','executive search firm'],'finance':['investment advisory firm','business lending company'],'logistics':['third party logistics provider','freight forwarding company']}
IND={'software':'Software Development','agencies':'Advertising Services','manufacturing':'Manufacturing','staffing':'Staffing and Recruiting','finance':'Financial Services','logistics':'Transportation, Logistics, Supply Chain and Storage'}
BIG=['Retail','Hospitals and Health Care','Banking','Insurance','Construction','Food and Beverage Services','Utilities','Hospitality','Telecommunications','Motor Vehicle Manufacturing','Oil and Gas','Pharmaceutical Manufacturing','Real Estate','Airlines and Aviation','Consumer Services','Business Consulting and Services','Wholesale','Media Production','Entertainment Providers','Machinery Manufacturing','Truck Transportation','Food and Beverage Manufacturing']
BM=['corporate headquarters','corporate office','company headquarters']   # Google Maps, for big companies
J=[];T=[]
def add(ep,b,t): J.append((ep,b)); T.append(t)
for n,qs in LQ.items():
    for c in CITY:
        for x in qs:
            for p in(1,2): add('places',{'q':f'{x} in {c}','gl':'us','page':p},('maps',n,c))
for n,qs in MQ.items():
    for c in CITY:
        for x in qs:
            for p in(1,2): add('places',{'q':f'{x} in {c}','gl':'us','page':p},('maps',n,c))
for c in CITY:
    for x in BM:
        for p in(1,2,3): add('places',{'q':f'{x} in {c}','gl':'us','page':p},('maps','large',c))
for n,qs in SQ.items():
    for c in CITY:
        for x in qs:
            for p in(1,2): add('search',{'q':f'{x} {c}','gl':'us','page':p},('search_org',n,c))
for n,i in IND.items():
    for s in STATE:
        for z in('51-200','201-500','501-1,000'):
            add('search',{'q':f'site:linkedin.com/company "Industry: {i}" "Company size: {z} employees" "{s}"','gl':'us'},('search_li',n,z))
for i in BIG:
    for z in('1,001-5,000','5,001-10,000','10,001+'):
        for s in random.Random('rerun'+i+z).sample(STATE,8):
            add('search',{'q':f'site:linkedin.com/company "Industry: {i}" "Company size: {z} employees" "{s}"','gl':'us'},('search_li','large',z))
print('calls',len(J),flush=True)
if len(sys.argv)>1: J,T=J[::len(J)//int(sys.argv[1])],T[::len(T)//int(sys.argv[1])]
R=many(J,40); json.dump([[t,r] for t,r in zip(T,R)],open('gather.json','w'))
C=collections.Counter()
for t,r in zip(T,R): C[t[0],t[1]]+=len(r.get('places') or r.get('organic') or [])
for k,v in sorted(C.items()): print(k,v)
print('empty answers',sum(not r for r in R))
