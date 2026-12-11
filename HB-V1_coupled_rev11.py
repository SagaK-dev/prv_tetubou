"""Illustrative planar coupled oscillator, not a model of actual hardware or design loads.
SI units. Coordinates measured from gravity-loaded equilibrium; no active joint torque.
Run with numpy and scipy. Output CSVs alongside this script.
"""
from pathlib import Path
import csv
import numpy as np
from scipy.integrate import solve_ivp
m,g,r,k,mb,mf=70.,9.80665,1.2,.48,8.,35.
I=m*(r*r+k*k); grav=np.array([0.,-g]); w0=2.
# Hypothetical lumped spring/damper values, not derived from any pipe or clamp.
CASES={'soft':(20000.,40000.,80.,120.),'middle':(50000.,100000.,80.,120.),'stiff':(200000.,400000.,80.,120.),'lossless':(50000.,100000.,0.,0.)}

def calc(y,p):
    kb,kf,cb,cf=p
    b,f,th=y[:2],y[2:4],y[4]; vb,vf,w=y[5:7],y[7:9],y[9]
    n=np.array([np.sin(th),np.cos(th)]); e=np.array([np.cos(th),-np.sin(th)])
    s=kb*(b-f)+cb*(vb-vf); h=kf*f+cf*vf
    M=np.zeros((3,3)); M[:2,:2]=(mb+m)*np.eye(2); M[:2,2]=M[2,:2]=m*r*e; M[2,2]=I
    aa=np.linalg.solve(M,np.r_[-s+m*r*n*w*w,m*r*(e@grav)])
    ab,al=aa[:2],aa[2]; af=(s-h)/mf
    ac=ab+r*e*al-r*n*w*w
    hand=m*(grav-ac)
    # Forces including static preload: bar->frame and frame->ground.
    bf=s+np.array([0.,-(m+mb)*g]); ground=h+np.array([0.,-(m+mb+mf)*g])
    loss=cb*np.dot(vb-vf,vb-vf)+cf*np.dot(vf,vf)
    energy=.5*mb*(vb@vb)+.5*mf*(vf@vf)+.5*m*((vb+r*e*w)@(vb+r*e*w))+.5*m*k*k*w*w+.5*kb*((b-f)@(b-f))+.5*kf*(f@f)+m*g*r*np.cos(th)
    # Check actual force balance with preload, not only energy.
    residual=max(np.linalg.norm(mb*ab-(hand+mb*grav-bf)),np.linalg.norm(mf*af-(bf+mf*grav-ground)))
    return np.r_[vb,vf,w,ab,af,al,loss], hand,bf,ground,energy,residual

def run(p,step=.002,rtol=1e-9,prepared=False):
    y0=np.zeros(11); y0[9]=w0
    if prepared:
        # Initial deflections compatible with rigid-pivot centripetal force.
        delta=m*r*w0*w0
        y0[3]=delta/p[1]; y0[1]=y0[3]+delta/p[0]
    def end(t,y):return y[4]-2*np.pi
    end.terminal=True;end.direction=1
    def turn(t,y):return y[9]
    turn.terminal=True;turn.direction=-1
    sol=solve_ivp(lambda t,y:calc(y,p)[0],(0,5),y0,events=[end,turn],rtol=rtol,atol=rtol*.01,max_step=step,dense_output=True,method='DOP853')
    assert sol.success
    t=np.linspace(0,sol.t[-1],2001); Y=sol.sol(t).T
    records=[]
    for ti,y in zip(t,Y):
        _,hand,bf,gr,en,res=calc(y,p)
        records.append([ti,np.degrees(y[4]),y[9],*y[:4],*hand,*bf,*gr,en,y[10],res])
    a=np.array(records); balance=a[:,13]+a[:,14] # indices verified below
    # columns: 0 time,1 angle,2 omega,3-6 displ,7-8 hand,9-10 bf,11-12 gr,13 energy,14 loss,15 residual
    metrics=np.array([t[-1],np.degrees(Y[-1,4]),np.max(np.linalg.norm(a[:,7:9],axis=1)),np.max(np.linalg.norm(a[:,9:11],axis=1)),np.max(np.linalg.norm(a[:,11:13],axis=1)),np.max(np.linalg.norm(Y[:,:2]-Y[:,2:4],axis=1)),np.max(np.linalg.norm(Y[:,2:4],axis=1)),np.max(np.abs(balance-balance[0]))/abs(balance[0]),np.max(a[:,15])])
    status='FULL_TURN' if len(sol.t_events[0]) else ('TURN_BACK' if len(sol.t_events[1]) else 'TIME_LIMIT')
    return a,metrics,status

def main():
    out=Path(__file__).resolve().parent
    header=['time_s','theta_deg','omega_rad_s','bar_y_m','bar_z_m','frame_y_m','frame_z_m','hand_y_N','hand_z_N','bar_to_frame_y_N','bar_to_frame_z_N','frame_to_ground_y_N','frame_to_ground_z_N','energy_J','dissipated_J','force_balance_residual_N']
    rows=[]
    with (out/'HB-V1_coupled_timeseries_rev11.csv').open('w',newline='') as fp:
        wr=csv.writer(fp);wr.writerow(['case',*header])
        for name,p in CASES.items():
            a,met,st=run(p); _,fine,st2=run(p,.001,1e-11)
            err=np.max(np.abs(met[:7]-fine[:7])/np.maximum(np.abs(fine[:7]),1e-8))
            assert st==st2 and err<1e-5 and met[7]<1e-7 and met[8]<1e-7
            rows.append([name,*p,st,*met,err]);wr.writerows([name,*row] for row in a)
            print(name,st,met,'convergence',err)
    # stiff-limit independent comparison against analytic rigid pivot.
    _,raw,rawstatus=run((2e8,4e8,0.,0.),.0005,1e-9)
    _,lim,st=run((2e8,4e8,0.,0.),.0005,1e-9,prepared=True)
    rigid=m*g+m*r*(w0*w0+4*m*g*r/I)
    # Initial conditions can excite high-frequency modes, so compare with a modest tolerance.
    print('rigid peak',rigid,'unprepared stiff peak',raw[2], 'prepared stiff peak',lim[2], 'status',st)
    print('Unprepared peak comparison:', 'PASS' if abs(raw[2]/rigid-1)<.05 else 'FAIL (initial transient)')
    assert st=='FULL_TURN' and abs(lim[2]/rigid-1)<.05
    with (out/'HB-V1_coupled_summary_rev11.csv').open('w',newline='') as fp:
        wr=csv.writer(fp);wr.writerow(['case','kb_N_m','kf_N_m','cb_Ns_m','cf_Ns_m','status','duration_s','end_angle_deg','peak_hand_N','peak_bar_to_frame_N','peak_ground_N','max_bar_relative_m','max_frame_m','energy_relative_residual','force_residual_N','step_refinement_relative_difference']);wr.writerows(rows)
    print('All verification assertions passed.')
if __name__=='__main__':main()
