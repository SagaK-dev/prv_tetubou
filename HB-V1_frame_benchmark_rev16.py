"""Dimensionless verification fixture only. Not an apparatus design or safety analysis.
Requires NumPy and HB-V1_beam_audit_rev09.py in the same folder.
"""
from pathlib import Path
import importlib.util, csv, numpy as np
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('beam',ROOT/'HB-V1_beam_audit_rev09.py')
b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
# All coordinates and section properties are arbitrary numerical test constants.
# They do not describe dimensions, steel properties or recommended geometry.
points=np.array([[-1,-1,0],[-1,1,0],[1,-1,0],[1,1,0],[-1,0,1],[1,0,1],[0,0,1]],float)
links=[(0,4),(1,4),(2,5),(3,5),(4,6),(6,5)]

def model(n,base):
    p=list(points.copy()); elems=[]
    for i,j in links:
        chain=[i]
        for k in range(1,n):
            chain.append(len(p)); p.append(points[i]+(points[j]-points[i])*k/n)
        chain.append(j); elems.extend(zip(chain[:-1],chain[1:]))
    p=np.array(p); K=np.zeros((6*len(p),6*len(p)))
    for i,j in elems:
        v=p[j]-p[i]; T=b.transform(v,[0,1,0]); L=np.linalg.norm(v)
        ke=T.T@b.local_stiffness(L,17,7,3,4,4,8)@T
        ids=np.r_[6*i:6*i+6,6*j:6*j+6]; K[np.ix_(ids,ids)]+=ke
    fixed=np.array([6*i+d for i in range(4) for d in range(6 if base=='fixed' else 3)])
    free=np.setdiff1d(np.arange(len(K)),fixed)
    assert np.allclose(K,K.T)
    assert np.linalg.eigvalsh(K[np.ix_(free,free)])[0]>0
    return p,K,free,fixed

def solve(n,base,load):
    p,K,free,fixed=model(n,base); F=np.zeros(len(K)); F[36:39]=load
    u=np.zeros(len(K)); u[free]=np.linalg.solve(K[np.ix_(free,free)],F[free]); R=(K@u-F).reshape(-1,6)
    errF=np.linalg.norm(R[:,:3].sum(0)+load)
    errM=np.linalg.norm((R[:,3:]+np.cross(p,R[:,:3])).sum(0)+np.cross(p[6],load))
    errE=abs(u@K@u-F@u)
    errR=np.linalg.norm((K@u-F)[free])
    assert max(errF,errM,errE,errR)<1e-8
    return u[36:39],R[:4],max(errF,errM,errE,errR)

def main():
    rows=[]; errs=[]
    for base in ('fixed','pinned'):
        for axis in range(3):
            load=np.eye(3)[axis]; ref,rr,e=solve(1,base,load)
            for n in (1,2,4):
                u,r,e=solve(n,base,load); rel=np.linalg.norm(u-ref)/np.linalg.norm(ref)
                assert rel<1e-8; errs.append(e)
                rows.append([base,'XYZ'[axis],n,*u,rel,e])
            u2,r2,e2=solve(2,base,-2*load)
            assert np.allclose(u2,-2*ref) and np.allclose(r2,-2*rr)
        u,r,_=solve(2,base,np.array([0,0,-1.])); assert np.allclose(r[:,2],.25)
    with (ROOT/'HB-V1_frame_benchmark_results_rev16.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['abstract_base','unit_load_axis','subdivisions_per_link','ux_abstract','uy_abstract','uz_abstract','mesh_relative_difference','max_residual_abstract']); w.writerows(rows)
    print('PASS: 18 static mesh cases; 6 load linearity checks; 2 vertical symmetry checks')
    print(f'maximum mesh difference={max(r[-2] for r in rows):.3e}; maximum residual={max(errs):.3e}')
    for r in rows:
        if r[2]==1: print(r[:6])
    print('Actual apparatus: NOT RUN. No physical units, no construction approval.')
if __name__=='__main__': main()
