"""Abstract numerical benchmark only; no physical dimensions, frequencies or design loads.
Requires Rev.0.16, Rev.0.9, Rev.0.12 CSV, numpy and scipy in same directory.
"""
import csv, hashlib, importlib.util
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('frame',ROOT/'HB-V1_frame_benchmark_rev16.py')
f=importlib.util.module_from_spec(spec); spec.loader.exec_module(f)

def local_mass(L,mu=2.,jr=.7):
    M=np.zeros((12,12)); lin=np.array([[2,1],[1,2]])/6
    for ids,c in [([0,6],mu*L),([3,9],jr*L)]: M[np.ix_(ids,ids)]=c*lin
    B=mu*L/420*np.array([[156,22*L,54,-13*L],[22*L,4*L**2,13*L,-3*L**2],[54,13*L,156,-22*L],[-13*L,-3*L**2,-22*L,4*L**2]])
    M[np.ix_([1,5,7,11],[1,5,7,11])]=B
    S=np.diag([1,-1,1,-1]); M[np.ix_([2,4,8,10],[2,4,8,10])]=S@B@S
    return M

def matrices(n,base):
    p,K,free,fixed=f.model(n,base); M=np.zeros_like(K); index=len(f.points); length=0.
    for i,j in f.links:
        chain=[i]+list(range(index,index+n-1))+[j]; index+=n-1
        for a,b in zip(chain[:-1],chain[1:]):
            v=p[b]-p[a]; L=np.linalg.norm(v); length+=L; T=f.b.transform(v,[0,1,0]); ids=np.r_[6*a:6*a+6,6*b:6*b+6]
            M[np.ix_(ids,ids)]+=T.T@local_mass(L)@T
    assert np.allclose(M,M.T)
    for axis in range(3):
        r=np.zeros(len(M)); r[axis::6]=1; assert np.isclose(r@M@r,2*length)
    K=K[np.ix_(free,free)]; M=M[np.ix_(free,free)]; vals,V=eigh(K,M); assert min(vals)>0
    err=np.linalg.norm(K@V-M@V*vals)/np.linalg.norm(K@V)
    orth=np.max(abs(V.T@M@V-np.eye(len(vals))))
    assert err<1e-9 and orth<1e-9
    B=np.eye(len(p)*6)[free,36:39]; return p,free,vals,V,B,err,orth

def history():
    path=ROOT/'HB-V1_spatial_timeseries_rev12.csv'
    with path.open() as fi: rows=[r for r in csv.DictReader(fi) if r['case']=='symmetric']
    t=np.array([float(r['time_s']) for r in rows]); F=np.array([[float(r['hand_'+a+'_N']) for a in 'xyz'] for r in rows]); assert len(t)==2001 and np.all(np.diff(t)>0)
    # Only waveform shape is reused. No dimensional load or timing is transferred.
    return 4*t/t[-1],F/np.max(np.linalg.norm(F,axis=1)),hashlib.sha256(path.read_bytes()).hexdigest()

def response(vals,V,B,t0,F0,zeta,steps):
    # Modal Newmark average acceleration; all modes retained; initial static equilibrium.
    t=np.linspace(0,4,steps+1); dt=t[1]; P=np.column_stack([np.interp(t,t0,F0[:,i]) for i in range(3)])@B.T@V
    w=np.sqrt(vals); c=2*zeta*w; q=P[0]/vals; v=np.zeros_like(q); a=P[0]-c*v-vals*q
    U=[q@V.T@B]; den=1+dt*c/2+dt**2*vals/4; residual=0.
    for p in P[1:]:
        qp=q+dt*v+dt**2*a/4; vp=v+dt*a/2; an=(p-c*vp-vals*qp)/den
        q=qp+dt**2*an/4; v=vp+dt*an/2; a=an
        residual=max(residual,np.max(abs(a+c*v+vals*q-p))); U.append(q@V.T@B)
    return t,np.array(U),residual

def main():
    t0,F0,sha=history(); modes=[]; results=[]; traces=[]; logs=[]
    for base in ('fixed','pinned'):
        for n in (1,2,4,8):
            p,free,vals,V,B,e,o=matrices(n,base); modes.append([base,n,len(vals),*list(np.sqrt(vals[:6])),e,o]);
        p,free,vals,V,B,e,o=matrices(4,base)
        for zeta in (0.,.03,.08):
            t,u,r=response(vals,V,B,t0,F0,zeta,4000); tt,uu,rr=response(vals,V,B,t0,F0,zeta,8000)
            diff=np.max(np.linalg.norm(u-uu[::2],axis=1))/np.max(np.linalg.norm(uu,axis=1)); assert diff<.002 and max(r,rr)<1e-8
            norm=np.linalg.norm(uu,axis=1); results.append([base,zeta,*np.max(abs(uu),axis=0),norm.max(),tt[norm.argmax()],diff,max(r,rr)])
            traces.extend([base,zeta,ti,*ui] for ti,ui in zip(tt[::8],uu[::8]))
    # Independent free-vibration oscillator using the same Newmark recurrence.
    w=2.; q=1.; v=0.; a=-w*w*q; dt=.001; maxerr=0.; maxenergy=0.
    for i in range(1,4001):
        qp=q+dt*v+dt*dt*a/4; vp=v+dt*a/2; a=-w*w*qp/(1+dt*dt*w*w/4); q=qp+dt*dt*a/4; v=vp+dt*a/2
        maxerr=max(maxerr,abs(q-np.cos(w*i*dt))); maxenergy=max(maxenergy,abs((v*v+w*w*q*q)/4-1))
    assert maxerr<1e-5 and maxenergy<1e-10
    def write(name,header,rows):
        with (ROOT/name).open('w',newline='') as fi: wr=csv.writer(fi); wr.writerow(header); wr.writerows(rows)
    write('HB-V1_modal_results_rev17.csv',['base','subdivisions','dof']+[f'omega{i}_abstract' for i in range(1,7)]+['eigen_residual','mass_orthogonality'],modes)
    write('HB-V1_dynamic_results_rev17.csv',['base','modal_damping_ratio','peak_abs_x','peak_abs_y','peak_abs_z','peak_norm','peak_time_abstract','time_refinement_relative_difference','max_modal_residual'],results)
    write('HB-V1_dynamic_traces_rev17.csv',['base','modal_damping_ratio','time_abstract','ux','uy','uz'],traces)
    logs=[f'input_sha256={sha}',f'PASS: {len(modes)} modal cases; mass translation identity, SPD, eigen residual, mass orthogonality',f'PASS: {len(results)} transient cases with 4000/8000 time intervals',f'PASS: oscillator analytical max error {maxerr:.3e}; relative energy error {maxenergy:.3e}',f'max time-refinement difference={max(r[-2] for r in results):.3e}', 'Actual apparatus, Hz, real displacement, resonance and safety: NOT ESTABLISHED.']
    (ROOT/'HB-V1_dynamic_validation_rev17.txt').write_text('\n'.join(logs)+'\n'); print('\n'.join(logs))
if __name__=='__main__': main()
