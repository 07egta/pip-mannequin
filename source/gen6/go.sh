#!/bin/bash
# go.sh DIR views...
cd /home/claude/cad-9f56; D=work/$1; shift
mkdir -p $D; cp -n project/design.json project/manifest.txt project/printer.txt $D/ 2>/dev/null
OUT=/home/claude/cad-9f56/$D python3 gen6/gen.py || exit 1
$(cat ../cadpath) model.export $D '{"file":"'$PWD/$D.json'"}' 2>&1 | grep -E 'WARNING [a-z_]+\.part|ERROR|FAULT|OVERLAP|error' | grep -v mirror | sort -u
for v in "$@"; do python3 gen6/show.py $D.json $D.$v.png $v; done
