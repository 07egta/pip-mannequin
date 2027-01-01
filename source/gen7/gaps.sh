#!/bin/bash
# the figures at full resolution: fig = the normal one (gap 0.30, grip 0.10), five clearances, arms with other grips for the hold test, and one without grip (nothing may touch)
cd "$(dirname "$0")"; export ST=.15
one(){ # name gap bite grip parts...
  n=$1; export FIG=$1 GAP=$2 BITE=$3 GRIP=$4; shift 4; python3 parts.py "$@" > build/$n.log 2>&1 && python3 check.py > build/$n.chk 2>&1 && echo "$n done" || echo "$n FAILED"; }
export -f one
one fig .30 .10 1
for b in 05 15 20; do cp build/fig.pkl build/b$b.pkl; done
printf '%s\n' "plain .30 .10 0" "g20 .20 .10 1" "g25 .25 .10 1" "g35 .35 .10 1" "g40 .40 .10 1" "b05 .30 .05 1 arm core" "b15 .30 .15 1 arm core" "b20 .30 .20 1 arm core" | xargs -P2 -I{} bash -c 'one {}'
