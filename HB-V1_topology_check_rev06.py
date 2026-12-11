"""Dimensionless pin-jointed topology benchmark, NOT a design or load rating."""
import numpy as np

def compatibility(ratio):
    # Normalized H=1, half-span a=B/(2H); fixed feet; two free apex nodes.
    # DOF: x5,y5,z5,x6,y6,z6; rows: four legs and axial-only bar.
    a=ratio/2
    s=a/np.hypot(a,1); c=1/np.hypot(a,1)
    return np.array([[0,s,c,0,0,0],[0,-s,c,0,0,0],
                     [0,0,0,0,s,c],[0,0,0,0,-s,c],[-1,0,0,1,0,0]])

if __name__=='__main__':
    mode=np.array([1.,0,0,1,0,0])/np.sqrt(2)
    for ratio in (.5,1.,1.5): # mathematical test points, not proposed dimensions
        C=compatibility(ratio)
        K=C.T@C  # all normalized axial spring constants = 1
        rank=np.linalg.matrix_rank(K)
        eigen=np.linalg.eigvalsh(K)
        residual=np.linalg.norm(K@mode)
        assert rank==5 and residual<1e-12
        print(f'B/H={ratio:g} rank={rank}/6 nullity={6-rank} residual={residual:.2e} eigenvalues={eigen.round(6)}')
    # A common x-directed force has nonzero projection onto the mechanism.
    f=np.array([1.,0,0,1,0,0]); assert abs(f@mode)>0
    print('PASS: expected mechanism detected; physical structure NOT VERIFIED')
