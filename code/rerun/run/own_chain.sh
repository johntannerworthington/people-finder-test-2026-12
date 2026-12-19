#!/bin/zsh
# rounds for the Treg tools in $1: check what is in with BounceBan, look up the next right person where the first got no working email, repeat
cd "$(dirname "$0")"; set -a; . ../../../.env; set +a
for r in 1 2 3; do
  CAP=${2:-250} python3 own_find.py run $1 | grep -v "to look up"
  python3 own_find.py save $1 | tail -20
  python3 own_score.py check | grep bounceban
done
python3 own_score.py
