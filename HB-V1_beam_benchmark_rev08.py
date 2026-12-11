"""Generic 3D Euler-Bernoulli beam verification, NOT a high-bar structural analysis.
All input numbers are arbitrary consistent units, not physical design values.
Requires NumPy. Local DOFs per node: [ux,uy,uz,rx,ry,rz].
"""
import numpy as np

def local_stiffness(L,E,G,A,Iy,Iz,J):
    K=np.zeros((12,12))
    def add(ids,M): K[np.ix_(ids,ids)]+=M
    for ids,c in [([0,6],E*A/L),([3,9],G*J/L)]:
        add(ids,c*np.array([[1,-1],[-1,1]]))
    B=np.array([[12,6*L,-12,6*L],[6*L,4*L**2,-6*L,2*L**2],[-12,-6*L,12,-6*L],[6*L,2*L**2,-6*L,4*L**2]])
    add([1,5,7,11],E*Iz/L**3*B)
    S=np.diag([1,-1,1,-1])
    add([2,4,8,10],E*Iy/L**3*(S@B@S))
    return K

def transform(ex,reference):
    ex=np.asarray(ex,dtype=float); ex/=np.linalg.norm(ex)
    ez=np.cross(ex,reference); ez/=np.linalg.norm(ez)
    ey=np.cross(ez,ex); R=np.stack([ex,ey,ez])
    return np.kron(np.eye(4),R)

def check():
    # Artificial verification constants, not material or apparatus specifications.
    L,E,G,A,Iy,Iz,J=2.,17.,7.,3.,5.,4.,6.
    K=local_stiffness(L,E,G,A,Iy,Iz,J)
    tol=1e-10
    results=[]
    def verify(name,val,expected):
        error=abs(val-expected)/max(abs(expected),1e-15)
        assert error<tol,(name,val,expected,error)
        results.append((name,val,expected,error))
    assert np.allclose(K,K.T)
    assert np.linalg.matrix_rank(K)==6
    assert np.linalg.eigvalsh(K)[0]>-1e-10
    # Cantilever, six fixed DOFs, unit generalized end force.
    C=K[6:,6:]
    for name,i,expected in [('axial',0,L/(E*A)),('bend_y',1,L**3/(3*E*Iz)),('bend_z',2,L**3/(3*E*Iy)),('torsion',3,L/(G*J))]:
        F=np.eye(6)[i]; u=np.linalg.solve(C,F)
        assert np.linalg.norm(C@u-F)<tol
        verify(name,u[i],expected)
    # Rotate the element and applied load, check energy invariance.
    T=transform([1,2,3],[0,0,1]); assert np.allclose(T@T.T,np.eye(12))
    Kg=T.T@K@T; F=T[6:,6:].T@np.eye(6)[1]; u=np.linalg.solve(Kg[6:,6:],F)
    verify('rotated_compliance',F@u,L**3/(3*E*Iz))
    # Two beam elements; simple supports in bending plane; center point load.
    K2=np.zeros((18,18)); el=local_stiffness(L/2,E,G,A,Iy,Iz,J)
    for start in (0,6): K2[start:start+12,start:start+12]+=el
    free=[5,7,11,17]; f=np.zeros(18); f[7]=1
    u=np.linalg.solve(K2[np.ix_(free,free)],f[free]); verify('simple_support_midspan',u[1],L**3/(48*E*Iz))
    for name,v,ref,err in results: print(f'{name}: numerical={v:.12g} analytical={ref:.12g} relative_error={err:.3e}')
    print('PASS: symmetry, rank, semidefiniteness, 6 analytic checks. Actual high bar NOT VERIFIED.')
    return results
if __name__=='__main__': check()
