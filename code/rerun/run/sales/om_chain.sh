#!/bin/zsh
# Openmart on its own API, sales and marketing: same checks as every other tool, earlier verdicts kept
cd "$(dirname "$0")"; set -a; . ../../../.env; set +a; set -e; export BEFORE=omapi
[ -f persons.before-omapi.json ] || { cp persons.json persons.before-omapi.json; cp people.json people.before-omapi.json; cp check/status.json check/status.before-omapi.json; }
python3 - <<'P'
import json
n=0
with open('out/openmart.jsonl','w') as f:
    for l in open('om_api/people.jsonl'):
        r=json.loads(l); f.write(json.dumps(dict(k=r['k'],s=r['s'],cost=0,j=r['j']))+'\n'); n+=1
print('out/openmart.jsonl',n,'companies')
P
echo "== people"; python3 people.py | grep -E "openmart|listminer"; python3 persons.py
echo "== li2"; python3 check/li2.py | tail -2
echo "== links"; python3 persons_links.py
for s in find judge title_ok believable status; do echo "== $s"; python3 check/$s.py | tail -3; done
echo "== keep"; python3 check/status_keep.py
echo "== own"; python3 own_saved.py | grep -i -E "openmart|prospeo|listminer"; python3 own_find.py save prospeo | tail -1
python3 own_score.py check | tail -2; python3 own_score.py | grep -i -E "openmart|lusha|listminer|fiber"
