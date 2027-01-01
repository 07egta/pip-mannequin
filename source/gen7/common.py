"""paths and the two small C helpers (built on first use)"""
import os,subprocess,ctypes
HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(HERE,'build','') ; os.makedirs(W,exist_ok=True)
MAKEHUMAN=os.environ.get('MAKEHUMAN',os.path.join(HERE,'..','..','..','makehumancommunity','makehuman'))      # clone of github.com/makehumancommunity/makehuman
FIG=W+os.environ.get('FIG','fig')+'.pkl'
def clib(n):
    so=W+n+'.so'; c=os.path.join(HERE,n+'.c')
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(c): t=f'{so}.{os.getpid()}'; subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',c,'-o',t,'-lm']); os.replace(t,so)
    return ctypes.CDLL(so)
