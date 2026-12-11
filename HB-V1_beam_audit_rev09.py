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
    # Reject undefined local axes instead of silently changing section orientation.
    ex=np.array(ex,dtype=float,copy=True); ref=np.array(reference,dtype=float,copy=True)
    if ex.shape!=(3,) or ref.shape!=(3,) or not np.all(np.isfinite(ex)) or not np.all(np.isfinite(ref)):
        raise ValueError('finite 3-vectors required')
    n=np.linalg.norm(ex); m=np.linalg.norm(ref)
    if n<=0 or m<=0: raise ValueError('zero direction vector')
    ex/=n; ref/=m
    ez=np.cross(ex,ref); q=np.linalg.norm(ez)
    if q<1e-10: raise ValueError('parallel or near-parallel reference: specify valid local orientation')
    ez/=q; ey=np.cross(ez,ex); R=np.stack([ex,ey,ez])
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
def extended_checks():
    # Synthetic unit-consistent beam, not apparatus geometry or loading.
    for ex,ref in [([0,0,1],[0,0,1]),([1,0,0],[1,1e-12,0]),([0,0,0],[0,0,1]),([1,0,0],[0,0,0]),([np.nan,0,0],[0,0,1])]:
        try: transform(ex,ref)
        except ValueError: pass
        else: raise AssertionError('invalid axes accepted')
    print('PASS: 5 invalid-axis cases rejected')
    for n in (1,2,4,8):
        L,E,G,A,Iy,Iz,J=2.,17.,7.,3.,5.,4.,6.
        ex=np.array([1.,2.,3.]); ex/=np.linalg.norm(ex)
        T=transform(ex,[0,0,1]); ke=T.T@local_stiffness(L/n,E,G,A,Iy,Iz,J)@T
        K=np.zeros((6*(n+1),6*(n+1)))
        for i in range(n): K[6*i:6*i+12,6*i:6*i+12]+=ke
        f=np.zeros(len(K)); f[-6:]=T[6:,6:].T@np.eye(6)[1]
        u=np.zeros(len(K)); u[6:]=np.linalg.solve(K[6:,6:],f[6:])
        reaction=K@u-f; F=f[-6:-3]; M=f[-3:]
        rel=abs(f@u-L**3/(3*E*Iz))/(L**3/(3*E*Iz))
        errF=np.linalg.norm(reaction[:3]+F); errM=np.linalg.norm(reaction[3:6]+M+np.cross(L*ex,F))
        assert rel<1e-8 and errF<1e-8 and errM<1e-8 and np.linalg.norm(reaction[6:])<1e-8
        print(f'PASS: mesh={n}, compliance_error={rel:.3e}, force_balance={errF:.3e}, moment_balance={errM:.3e}')
    print('Actual apparatus: NOT RUN / NOT VERIFIED')

if __name__=='__main__':
    check(); extended_checks()
