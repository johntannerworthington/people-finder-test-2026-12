# 25 Google results came back with a Google redirect link (google.com/goto?...) in place of the page's own address. Ask Google once more for those emails
# and keep the new answer beside the old one (cache key g2|domain|email), so web_where_found.py can give the real page. Private: holds emails.
import json,os,sqlite3,pathlib,urllib.request,collections,time
for f in (pathlib.Path('../../../.env'),pathlib.Path.home()/'.config/api-keys.env'):
    if f.exists():
        for l in f.read_text().splitlines():
            if '=' in l and not l.lstrip().startswith('#'): k,v=l.split('=',1); os.environ.setdefault(k.strip(),v.strip())
W=json.load(open('web/emails_by_tool.json')); db=sqlite3.connect('web/onsite_cache.sqlite'); c=collections.Counter()
get=lambda k:(lambda r:json.loads(r[0]) if r else None)(db.execute('SELECT j FROM c WHERE k=?',(k,)).fetchone())
for d,e in json.load(open('web/need_second_answer.json')):   # only the listed emails whose page link is a redirect (written by web_where_found.py)
    if get('g2|'+d+'|'+e) is not None: continue
    for a in range(3):
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request('https://google.serper.dev/search',data=json.dumps({'q':f'site:{d} "{e}"','gl':'us','hl':'en','autocorrect':False}).encode(),headers={'X-API-KEY':os.environ['SERPER_API_KEY'],'Content-Type':'application/json','User-Agent':'python'}),timeout=60)); break
        except Exception as x: j=None; time.sleep(2)
    if j is None: c['failed']+=1; continue
    new=[dict(link=o.get('link'),s=(o.get('title') or '')+' '+(o.get('snippet') or '')) for o in j.get('organic') or []]
    db.execute('INSERT OR REPLACE INTO c VALUES (?,?)',('g2|'+d+'|'+e,json.dumps(new))); db.commit(); c['asked again']+=1
    c['now has a real link whose snippet shows the email']+=int(any(e in o['s'].lower() and o.get('link') and 'google.com/goto' not in o['link'] for o in new)); c['still only redirect links']+=int(bool(new) and all('google.com/goto' in (o.get('link') or '') for o in new)); c['no results now']+=int(not new)
print(dict(c))
