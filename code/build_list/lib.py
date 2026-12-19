# shared helpers for the new company list (same rules as the first list)
import re,difflib
BAD=re.compile(r'(^|\.)(facebook|google|instagram|linkedin|yelp|linktr|wixsite|wix|youtube|twitter|x|tiktok|pinterest|reddit|quora|medium|wikipedia|indeed|glassdoor|ziprecruiter|clutch|goodfirms|g2|capterra|upcity|designrush|sortlist|thomasnet|builtin|builtinnyc|builtinchicago|builtinaustin|builtinboston|builtincolorado|builtinseattle|crunchbase|zoominfo|apollo|expertise|semrush|yellowpages|bbb|inc|forbes|themanifest|superpages|mapquest|manta|dnb|usnews|investopedia|nerdwallet|smartasset|bloomberg|businesswire|prnewswire|amazon|ebay|monster|careerbuilder|topagency|agencyspotter|digitalagencynetwork|iqsdirectory|mfg|industrynet|salary|comparably|f6s|techbehemoths|gartner|trustpilot|angi|thumbtack|chamberofcommerce|bizjournals|microsoft|apple|github|sba|wellfound|superside|hubspot|ensun|50pros|toptal|upwork|fiverr|freightwaves|inboundlogistics|themuse|simplyhired|huntscanlon|business|square|godaddysites|homeadvisor|houzz|nextdoor|findlaw|avvo|justia|martindale|lawyers|superlawyers|healthgrades|zocdoc|webmd|opencare|apartments|zillow|realtor|trulia|rent|1800dentist)\.[a-z.]+$|\.(gov|edu|mil)$|(^|\.)(gov|edu|org)\.|\.(uk|ca|in|au|de|fr|eu|ie|nz|sg|ph|pk|cn|br|mx|es|it|nl)$|square\.site|business\.site')
def dom(u):
    u=(u or '').lower().split('//')[-1].split('/')[0].split('?')[0].split(':')[0]; return u[4:] if u.startswith('www.') else u
root=lambda d:'.'.join(d.split('.')[-2:])
def szband(s):
    m=re.search(r'Company size:?\s*([\d,]+(?:\s*-\s*[\d,]+|\+)?) employees',s or '')
    if not m: return
    return {'1':'1-10','2-10':'1-10','0-1':'1-10','1-10':'1-10','11-50':'11-50','51-200':'51-200','201-500':'201-1000','501-1000':'201-1000','1001-5000':'1001-10000','5001-10000':'1001-10000','10001+':'10001+'}.get(m.group(1).replace(',','').replace(' ',''))
US='AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC'.split()
STN='alabama alaska arizona arkansas california colorado connecticut delaware florida georgia hawaii idaho illinois indiana iowa kansas kentucky louisiana maine maryland massachusetts michigan minnesota mississippi missouri montana nebraska nevada hampshire jersey mexico york carolina dakota ohio oklahoma oregon pennsylvania rhode tennessee texas utah vermont virginia washington wisconsin wyoming'.split()
def hq(s):
    m=re.search(r'Headquarters:?\s*([^.]*)',s or ''); return m.group(1).strip() if m else ''
isus=lambda h: bool(re.search(r',\s*('+'|'.join(US)+r')\b',h)) or any(w in h.lower() for w in STN) or 'united states' in h.lower()
site=lambda s:(re.search(r'(https?://[^\s]+?)[.,]?\s+(?:External link|Industry)',s or '') or re.search(r'(https?://[^\s]+)',s or ''))
slug=lambda u:(re.search(r'linkedin\.com/company/([^/?#]+)',u or '') or [0,''])[1].lower()
def q(name,d): return ('search',{'q':f'site:linkedin.com/company {name} {d} "Company size"','gl':'us'})
def read(r,d=None,sl=None):
    best=None
    for o in r.get('organic') or []:
        if not slug(o['link']): continue
        s=o.get('snippet') or ''; z=szband(s); m=site(s); w=dom(m.group(1).rstrip('.,')) if m else ''
        if sl and slug(o['link'])!=sl: continue
        if z and (best is None or (d and w==d)): best=dict(size=z,hq=hq(s),us=isus(hq(s)),w=w,li=o['link'],t=o['title'],s=s)
        if best and d and best['w']==d: break
    return best
key=lambda x:re.sub('[^a-z0-9]','',re.sub(r'\b(inc|llc|corp|corporation|company|co|ltd|the|group|usa)\b','',x.lower()))
def namehit(name,title):
    a,b=key(name),key(title); return bool(a and b) and (a in b or b in a or difflib.SequenceMatcher(None,a,b).ratio()>.75)
