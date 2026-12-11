"""Illustrative rigid-body giant swing; NOT design loads or safety validation."""
import numpy as np
from pathlib import Path
import csv
from scipy.integrate import solve_ivp
M=70.; G=9.80665; H=3.; HEIGHT=1.75; LENGTH=HEIGHT+.45
CASES=[('A',1.20,.48,1.),('B',1.20,.48,2.),('C',1.20,.48,3.),('D',1.05,.48,2.),('E',1.30,.48,2.)]

def simulate(r,k,w0,n=3601):
    # theta=0 at handstand; y forwards, z upwards. Rigid bar pivot, no friction or muscular work.
    q=np.linspace(0,2*np.pi,n); j=r*r+k*k
    w=np.sqrt(w0*w0+2*G*r/j*(1-np.cos(q)))
    al=G*r/j*np.sin(q)
    t=np.r_[0,np.cumsum(np.diff(q)*(1/w[1:]+1/w[:-1])/2)]
    ay=r*(al*np.cos(q)-w*w*np.sin(q)); az=-r*(al*np.sin(q)+w*w*np.cos(q))
    fy=-M*ay; fz=-M*(az+G); f=np.hypot(fy,fz)
    e=.5*M*j*w*w+M*G*r*np.cos(q)
    assert np.ptp(e)<1e-8
    # Independent time-domain ODE and full-turn event.
    def rhs(t,x):return [x[1],G*r/j*np.sin(x[0])]
    def end(t,x):return x[0]-2*np.pi
    end.terminal=True; end.direction=1
    sol=solve_ivp(rhs,[0,20],[0,w0],events=end,rtol=1e-10,atol=1e-12,max_step=.01)
    assert abs(sol.t_events[0][0]-t[-1])<1e-5
    return np.column_stack([t,np.degrees(q),w,r*w,LENGTH*w,fy,fz,f,f/(M*G),H+r*np.cos(q),H+LENGTH*np.cos(q)])

def main():
    out=Path(__file__).resolve().parent
    header=['case','time_s','angle_deg','omega_rad_s','com_speed_m_s','toe_speed_m_s','force_y_N','force_z_N','force_total_N','bodyweight_ratio','com_z_m','toe_z_m']
    with (out/'HB-V1_giant_swing_timeseries_rev10.csv').open('w',newline='') as fp:
        writer=csv.writer(fp);writer.writerow(header)
        for name,r,k,w in CASES:
            a=simulate(r,k,w); writer.writerows([name,*row] for row in a)
            print(name, 'period',a[-1,0], 'max force',max(a[:,7]),'max horizontal',max(abs(a[:,5])),'min vertical',min(a[:,6]),'max vertical',max(a[:,6]),'max speed',max(a[:,3]),'peak angle',a[a[:,7].argmax(),1], 'min toe',min(a[:,10]))
    print('Energy and independent ODE time checks passed (all cases).')
if __name__=='__main__':main()
