"""Dimensionless sensitivity benchmark; not physical design or approval."""
import numpy as np
import csv
from pathlib import Path

def baseline(ratio=1.0):
    a=ratio/2; s=a/np.hypot(a,1); c=1/np.hypot(a,1)
    C=np.array([[0,s,c,0,0,0],[0,-s,c,0,0,0],[0,0,0,0,s,c],[0,0,0,0,-s,c],[-1,0,0,1,0,0]])
    return C.T@C

def matrix(k1,k2):
    return baseline()+np.diag([k1,0,0,k2,0,0])

def evaluate(label,k1,k2):
    K=matrix(k1,k2); eig=np.linalg.eigvalsh(K); rank=np.linalg.matrix_rank(K)
    f=np.array([1.,0,0,1.,0,0])/np.sqrt(2)
    if rank==6:
        u=np.linalg.solve(K,f); compliance=float(f@u)
        assert np.linalg.norm(K@u-f)<1e-9
        assert abs(compliance-(4+k1+k2)/(2*(k1+k2+k1*k2)))<1e-8
        cond=float(eig[-1]/eig[0])
    else: compliance=cond=float('inf')
    return [label,k1,k2,rank,float(eig[0]),cond,compliance]

if __name__=='__main__':
    rows=[evaluate('baseline',0,0)]
    for k in (0.001,0.01,0.1,1.0):
        rows.append(evaluate('symmetric',k,k))
    rows += [evaluate('one-sided',0.1,0),evaluate('asymmetric',0.1,0.01)]
    assert rows[0][3]==5 and all(r[3]==6 for r in rows[1:])
    for r in rows[1:5]: assert abs(r[-1]-1/r[1])<1e-8
    path=Path(__file__).with_name('HB-V1_sensitivity_results_rev07.csv')
    with path.open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['case','k1_normalized','k2_normalized','rank','min_eigenvalue','condition_number','normalized_compliance']);w.writerows(rows)
    for r in rows: print(r)
    print('PASS: rank, analytic compliance and solve residual checks; real structure NOT VERIFIED')
