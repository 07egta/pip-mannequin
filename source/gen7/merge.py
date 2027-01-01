"""python3 merge.py base patch : a quick figure out of one rebuilt group"""
import pickle,sys; from common import W; a=pickle.load(open(W+sys.argv[1]+'.pkl','rb')); b=pickle.load(open(W+sys.argv[2]+'.pkl','rb')); a.update(b); pickle.dump(a,open(W+sys.argv[2]+'.pkl','wb'))
