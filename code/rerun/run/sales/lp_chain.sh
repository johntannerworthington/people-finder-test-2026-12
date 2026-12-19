#!/bin/zsh
# LocalPipe, sales and marketing: same checks as every other tool, earlier verdicts kept
cd "$(dirname "$0")"; set -a; . ../../../.env; set +a; set -e
echo "== people"; python3 people.py | tail -3; python3 persons.py
echo "== li2"; python3 check/li2.py | tail -2
echo "== links"; python3 persons_links.py
for s in find judge title_ok believable status; do echo "== $s"; python3 check/$s.py | tail -3; done
echo "== keep"; python3 check/status_keep.py
echo "== own"; python3 own_saved.py | grep -i -E "localpipe|prospeo"; python3 own_find.py save prospeo | tail -2
python3 own_score.py check | tail -3; python3 own_score.py | grep -i -E "localpipe|prospeo|lusha"
python3 ../../../code/rerun/reach.py sales | tail -5
