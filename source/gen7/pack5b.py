"""loosen that row: every figure free to slide and turn, side of the square plate shrunk step by step"""
import numpy as np,json,sys,time; import pack5; from pack5 import u,Y; from shapely.affinity import translate as tr,rotate as ro; import shapely; from multiprocessing import Pool
GAP=2.4; A=u.simplify(.35).buffer(GAP/2,quad_segs=2).simplify(.05)
def put(p): return tr(ro(A,p[2],origin=(0,0)),p[0],p[1])
def cost(G,side,i): b=G[i].bounds; o=sum(max(0,v)**2 for v in(-side/2-b[0],-side/2-b[1],b[2]-side/2,b[3]-side/2))*3; return o
def run(seed):
    r=np.random.default_rng(seed); j=json.load(open('plate5.json')); P=np.array(j['pos']); t=np.radians(j['turn']); R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]); P=P@R.T; a=j['turn']
    X=np.array([[*p,a+180*(k%2)] for k,p in enumerate(P)]); G=[put(x) for x in X]; b=np.array([g.bounds for g in G]); X[:,:2]-=[(b[:,0].min()+b[:,2].max())/2,(b[:,1].min()+b[:,3].max())/2]; G=[put(x) for x in X]; side=256.5; good=None; t0=time.time(); T=1.
    def E(i,g): return cost([g],side,0)+sum(g.intersection(G[k]).area for k in range(5) if k!=i and g.intersects(G[k]))
    while time.time()-t0<80:
        bad=0
        for i in r.permutation(5):
            e=E(i,G[i]); 
            for _ in range(4):
                s=r.choice([.15,.6,2.]); x=X[i]+r.normal(size=3)*[s,s,s*.7]; g=put(x); f=E(i,g)
                if f<e or r.random()<np.exp(-(f-e)/.15): X[i]=x; G[i]=g; e=f
            bad+=e
        if bad<.02:
            b=np.array([g.bounds for g in G]); good=(max(b[:,2].max()-b[:,0].min(),b[:,3].max()-b[:,1].min())-GAP,X.copy()); side=min(side,good[0]+GAP)-.7
    return good
if __name__=='__main__':
    with Pool(3) as p: o=[x for x in p.map(run,range(3)) if x]
    o.sort(key=lambda x:x[0]); print([round(x[0],1) for x in o]); json.dump(dict(size=o[0][0],place=o[0][1].tolist(),gap=GAP),open('plate5b.json','w')); print(o[0][1].round(1).tolist())
