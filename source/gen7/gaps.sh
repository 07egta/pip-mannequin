#!/bin/bash
# the five clearances at full resolution; fig.pkl (0.30) is the normal figure
cd "$(dirname "$0")"
for g in 30 20 25 35 40; do f=g$g; [ $g = 30 ] && f=fig; GAP=.$g FIG=$f ST=.15 python3 parts.py > build/$f.log 2>&1; GAP=.$g FIG=$f python3 check.py > build/$f.chk 2>&1; echo "$g done"; done
