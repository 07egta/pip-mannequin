#!/bin/bash
# quick rebuild of legs and arms into figure $1 (coarse), then locate what touches
cd "$(dirname "$0")"; export FIG=$1; cp build/$1.pkl build/$1a.pkl; (python3 parts.py leg >/dev/null)& (FIG=$1a python3 parts.py arm >/dev/null)& wait
python3 - $1 <<'P'
import pickle,sys; n=sys.argv[1]; a=pickle.load(open(f'build/{n}.pkl','rb')); b=pickle.load(open(f'build/{n}a.pkl','rb')); [a.__setitem__(k,b[k]) for k in b if k.startswith(('upper','fore','hand'))]; pickle.dump(a,open(f'build/{n}.pkl','wb'))
P
rm build/$1a.pkl
