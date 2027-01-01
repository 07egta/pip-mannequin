"""layer by layer: material that starts in the air (no support below within one layer), and wide unsupported growth"""
import sys,numpy as np; from see import load; from check import man; from multiprocessing import Pool
L=.16
def run(a):
    k,v,f=a; import trimesh; q=man(trimesh.Trimesh(v,f,process=False)).rotate((-90,0,0))  # h -> up
    b=q.bounding_box(); top=b[5]; out=[]; prev=None; z=.1; first=None
    if b[2]<-.01 and top<.2: q=q.rotate((180,0,0)); top=q.bounding_box()[5]
    while z<top:
        s=q.slice(z)
        if prev is None: first=s.area()
        else:
            for p in s.decompose():
                if p.area()>.02 and (p^prev).area()<.01: bb=p.bounds(); out.append(('ISLAND',round(z,2),round(p.area(),2),[round(t,1) for t in bb]))
            over=s-prev.offset(.35)            # steeper than ~65 deg from vertical
            for p in over.decompose():
                if p.area()>1.: bb=p.bounds(); out.append(('wide',round(z,2),round(p.area(),2),[round(t,1) for t in bb]))
        prev=s; z+=L
    return k,round(first,1),out
if __name__=='__main__':
    P=load()
    with Pool(4) as p:
        for k,a,o in p.imap(run,[(k,t.vertices,t.faces) for k,t in P.items() if not k.endswith('_l')],1):
            print(k,'first layer',a); [print('   ',*x) for x in sorted(o,key=lambda x:(x[0]!='ISLAND',-x[2]))[:10]]
