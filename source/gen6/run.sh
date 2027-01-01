#!/bin/bash
# run.sh NAME views... : split + build + render; also builds NAMEg without grip rings for clean clash tests
cd /home/claude/mh; [ -n "$NOSPLIT" ] || python3 fsplit.py; cd ../cad-9f56/gen6; n=$1; bash go.sh "$@"; GRIP=0 bash go.sh ${n}g
