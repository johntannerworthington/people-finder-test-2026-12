#!/bin/zsh
cd "$(dirname "$0")"; set -a; . ../../../.env; set +a
for r in 1 2 3; do
  python3 own_direct.py run quickenrich,blitz,aiark | grep done
  python3 own_direct.py save quickenrich,blitz,aiark
  python3 own_score.py check | grep bounceban
done
