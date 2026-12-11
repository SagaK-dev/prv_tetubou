"""Dimensionless verification only. No actual apparatus, physical units or design loads.
Requires Rev.17, Rev.16, Rev.09 in same directory; numpy, scipy.
"""
from pathlib import Path
import csv, hashlib, importlib.util
import numpy as np
from scipy.integrate import solve_ivp
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('dynamic',ROOT/'HB-V1_dynamic_benchmark_rev17.py')
dyn=importlib.util.module_from_spec(spec); spec.loader.exec_module(dyn)
# Arbitrary benchmark values, NOT scaled physical parameters.
m,r,k,g,w0=1.5,.6,.25,1.,1.4
J=m*(r*r+k*k)

def run(base,zeta,eta,step,rtol):
    _,_,lam,V,B,_,_=dyn.matrices(2,base)
    P=eta*B.T@V; n=len(lam); damp=2*zeta*np.sqrt(lam)
    Ainv=np.linalg.inv(np.eye(n)+m*P.T@P)
    grav=np.array([0.,0.,-g]); y0=np.zeros(2*n+3); y0[2*n+1]=w0
    def evaluate(y):
        q,v,th,w=y[:n],y[n:2*n],y[2*n],y[2*n+1]
        er=np.array([0.,np.sin(th),np.cos(th)]); et=np.array([0.,np.cos(th),-np.sin(th)])
        c=m*r*P.T@et
        rhs=-damp*v-lam*q+m*r*P.T@er*w*w
        tau=m*r*(et@grav)
        a0=Ainv@rhs; ac=Ainv@c; denom=J-c@ac
        assert denom>0
        alpha=(tau-c@a0)/denom; a=a0-ac*alpha
        hand=m*(grav-P@a-r*et*alpha+r*er*w*w)
        energy=.5*(v@v)+.5*np.dot(lam*q,q)+.5*m*np.linalg.norm(P@v+r*et*w)**2+.5*m*k*k*w*w+m*g*r*np.cos(th)
        loss=np.dot(damp*v,v)
        resid=np.linalg.norm(a+damp*v+lam*q-P.T@(hand-m*grav))
        return np.r_[v,a,w,alpha,loss],hand,energy,resid,P@q
    def end(t,y): return y[2*n]-2*np.pi
    end.terminal=True; end.direction=1
    def turn(t,y): return y[2*n+1]
    turn.terminal=True; turn.direction=-1
    sol=solve_ivp(lambda t,y:evaluate(y)[0],(0,20),y0,method='DOP853',rtol=rtol,atol=rtol*.01,max_step=step,events=[end,turn],dense_output=True)
    assert sol.success
    t=np.linspace(0,sol.t[-1],1001); Y=sol.sol(t).T; rows=[]
    for ti,y in zip(t,Y):
        _,hand,E,res,u=evaluate(y)
        rows.append([ti,np.degrees(y[2*n]),y[2*n+1],*u,*hand,E,y[-1],res])
    a=np.array(rows); bal=a[:,9]+a[:,10]
    met=np.array([t[-1],a[-1,1],np.max(np.linalg.norm(a[:,6:9],axis=1)),np.max(np.linalg.norm(a[:,3:6],axis=1)),np.max(abs(bal-bal[0]))/abs(bal[0]),np.max(a[:,11])])
    status='FULL_TURN' if len(sol.t_events[0]) else 'TURN_BACK' if len(sol.t_events[1]) else 'TIME_LIMIT'
    return a,met,status,n

def main():
    cases=[('rigid_reference','fixed',0.,0.),('fixed_lossless','fixed',0.,1.),('fixed_damped','fixed',.03,1.),('pinned_damped','pinned',.03,1.)]
    summary=[]; trace=[]; logs=[]
    for name,base,z,eta in cases:
        a,met,status,n=run(base,z,eta,.01,1e-9); fine,ref,status2,_=run(base,z,eta,.005,1e-11)
        diff=max(abs(met[:4]-ref[:4])/np.maximum(abs(ref[:4]),1e-8)); assert status==status2 and diff<1e-4 and max(met[4],ref[4])<1e-7 and max(met[5],ref[5])<1e-8
        if eta==0:
            expected=w0*w0+2*m*g*r/J*(1-np.cos(np.radians(fine[:,1])))
            err=np.max(abs(fine[:,2]**2-expected)); assert err<1e-7 and ref[3]==0
            logs.append(f'PASS rigid analytic omega squared max abs error={err:.3e}')
        summary.append([name,base,z,eta,n+1,status,*ref,diff]); trace.extend([name,*row] for row in fine)
        logs.append(f'PASS {name}: {status}; energy={ref[4]:.3e}; force residual={ref[5]:.3e}; refinement={diff:.3e}')
    def write(name,header,rows):
        with (ROOT/name).open('w',newline='') as f: w=csv.writer(f);w.writerow(header);w.writerows(rows)
    write('HB-V1_bidirectional_summary_rev18.csv',['case','support','damping_ratio','coupling','dof','status','duration_abstract','end_angle_deg','peak_force_abstract','peak_pivot_displacement_abstract','energy_relative_error','modal_force_residual','refinement_relative_difference'],summary)
    write('HB-V1_bidirectional_traces_rev18.csv',['case','time_abstract','theta_deg','omega_abstract','ux_abstract','uy_abstract','uz_abstract','fx_abstract','fy_abstract','fz_abstract','energy_abstract','dissipation_abstract','force_residual'],trace)
    for fname in ['HB-V1_dynamic_benchmark_rev17.py','HB-V1_frame_benchmark_rev16.py','HB-V1_beam_audit_rev09.py']:
        logs.append(fname+' SHA256 '+hashlib.sha256((ROOT/fname).read_bytes()).hexdigest())
    logs.append('Physical apparatus validation, actual human 70 kg/175 cm, individual clamp/soil behavior and construction: NOT ESTABLISHED.')
    (ROOT/'HB-V1_bidirectional_validation_rev18.txt').write_text('\n'.join(logs)+'\n'); print('\n'.join(logs));print(*summary,sep='\n')
if __name__=='__main__': main()
