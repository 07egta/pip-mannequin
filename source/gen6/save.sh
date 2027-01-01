#!/bin/bash
# save.sh : write the project folder and its meshes
cd /home/claude/cad-9f56 && GRIP=1 OUT=/home/claude/cad-9f56/project python3 gen6/gen.py && $(cat ../cadpath) model.build project "{\"picture\":\"$PWD/work/pic.png\"}" 2>&1 | grep -E 'bodies|overlap|OVERLAP|ERROR|PROBLEM|FAULT' 
