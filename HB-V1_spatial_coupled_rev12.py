"""Illustrative reduced-order 3D oscillator; not actual hardware or design loads.
Requires NumPy and SciPy. Hypothetical stiffnesses, no member sizing.
"""
from pathlib import Path
import csv
import numpy as np
from scipy.integrate import solve_ivp
m,g,r,k,mb,mf=70.,9.80665,1.2,.48,8.,35.
I=m*(r*r+k*k); G=np.array([0.,0.,-g]); w0=2.
# Left interpolation weight, left/right stiffness factors, x-y cross coupling.
CASES={'symmetric':(.5,1.,1.,0.),'offset':(.7,1.,1.,0.),'unequal':(.5,.6,1.4,0.),'spatial':(.7,.6,1.4,.15),'mirror':(.3,1.4,.6,.15)}
def matrices(p):
    a,l,h,c=p; B=np.array([[1.,c,0.],[c,1.,0.],[0.,0.,1.]])
    return np.array([a,1-a]),np.eye(3)*50000,np.eye(3)*80,50000*l*B,50000*h*B,np.eye(3)*60

def calc(y,mat):
    a,Kb,Cb,Kl,Kr,Cf=mat
    q=y[:9].reshape(3,3); v=y[10:19].reshape(3,3); th,w=y[9],y[19]
    n=np.array([0.,np.sin(th),np.cos(th)]); e=np.array([0.,np.cos(th),-np.sin(th)])
    d=q[0]-a@q[1:]; dv=v[0]-a@v[1:]; s=Kb@d+Cb@dv
    h=np.array([Kl@q[1]+Cf@v[1],Kr@q[2]+Cf@v[2]])
    M=np.zeros((4,4)); M[:3,:3]=(mb+m)*np.eye(3); M[:3,3]=M[3,:3]=m*r*e; M[3,3]=I
    z=np.linalg.solve(M,np.r_[-s+m*r*n*w*w,m*r*(e@G)])
    ab,al=z[:3],z[3]; af=(a[:,None]*s-h)/(mf/2)
    hand=m*(G-(ab+r*e*al-r*n*w*w)); bf=s+(m+mb)*G
    ground=h+(a[:,None]*(m+mb)+mf/2)*G
    res=max(np.linalg.norm(mb*ab-(hand+mb*G-bf)),np.max(np.linalg.norm((mf/2)*af-(a[:,None]*bf+(mf/2)*G-ground),axis=1)))
    loss=dv@Cb@dv+sum(vi@Cf@vi for vi in v[1:])
    energy=.5*mb*(v[0]@v[0])+.5*(mf/2)*np.sum(v[1:]**2)+.5*m*np.sum((v[0]+r*e*w)**2)+.5*m*k*k*w*w+.5*d@Kb@d+.5*q[1]@Kl@q[1]+.5*q[2]@Kr@q[2]+m*g*r*np.cos(th)
    return np.r_[v.ravel(),w,ab,af.ravel(),al,loss],hand,bf,ground,d,energy,res

def run(p,step=.003,rtol=1e-9):
    mat=matrices(p); y=np.zeros(21);y[19]=w0
    def end(t,y):return y[9]-2*np.pi
    end.terminal=True;end.direction=1
    def turn(t,y):return y[19]
    turn.terminal=True;turn.direction=-1
    sol=solve_ivp(lambda t,y:calc(y,mat)[0],(0,5),y,events=[end,turn],rtol=rtol,atol=rtol*.01,max_step=step,dense_output=True,method='DOP853')
    assert sol.success and len(sol.t_events[0]),'full turn not obtained'
    t=np.linspace(0,sol.t[-1],2001); Y=sol.sol(t).T
    rows=[]
    for ti,y in zip(t,Y):
        _,hand,bf,gr,d,en,res=calc(y,mat)
        rows.append([ti,np.degrees(y[9]),y[19],*y[:9],*hand,*bf,*gr.ravel(),*d,en,y[20],res])
    A=np.array(rows); norm=lambda x:np.linalg.norm(x,axis=1); en=A[:,27]+A[:,28]
    metrics=np.array([t[-1],max(norm(A[:,12:15])),max(norm(A[:,18:21])),max(norm(A[:,21:24])),max(norm(A[:,18:21]+A[:,21:24])),max(norm(A[:,24:27])),max(norm(A[:,6:9])),max(norm(A[:,9:12])),max(abs(A[:,3])),max(abs(A[:,6])),max(abs(A[:,9])),max(abs(en-en[0]))/abs(en[0]),max(A[:,29])])
    return A,metrics

def main():
    out=Path(__file__).resolve().parent
    labels=['duration_s','peak_hand_N','peak_left_ground_N','peak_right_ground_N','peak_net_ground_N','peak_bar_relative_m','peak_left_displacement_m','peak_right_displacement_m','peak_bar_x_m','peak_left_x_m','peak_right_x_m','energy_relative_error','force_residual_N']
    allrows=[]; results={}
    with (out/'HB-V1_spatial_timeseries_rev12.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['case','time_s','angle_deg','omega_rad_s',*[f'{n}_{j}_m' for n in ['bar','left','right'] for j in 'xyz'],*[f'{n}_{j}_N' for n in ['hand','bar_to_frame','ground_left','ground_right'] for j in 'xyz'],*[f'bar_relative_{j}_m' for j in 'xyz'],'energy_J','loss_J','force_residual_N'])
        for name,p in CASES.items():
            A,met=run(p); _,fine=run(p,.0015,1e-11)
            err=max(abs(met[:11]-fine[:11])/np.maximum(abs(fine[:11]),1e-8))
            assert err<1e-5 and met[-2]<1e-7 and met[-1]<1e-7
            results[name]=met; allrows.append([name,*p,*met,err]);wr.writerows([name,*row] for row in A)
            print(name,met,'refinement',err)
    a,b=results['spatial'],results['mirror']; assert np.allclose(a[:11],b[[0,1,3,2,4,5,7,6,8,10,9]],rtol=1e-8,atol=1e-8)
    print('PASS support-label exchange, 5 cases energy/force/step checks')
    import importlib.util
    prev=out/'HB-V1_coupled_rev11.py'
    if prev.exists():
        spec=importlib.util.spec_from_file_location('prev',prev); mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        _,old,status=mod.run(mod.CASES['middle']); new=results['symmetric']
        assert status=='FULL_TURN' and np.allclose(new[[0,1,4,5,6]],old[[0,2,4,5,6]],rtol=1e-6,atol=1e-8)
        print('PASS planar regression (duration, hand, ground, relative and frame displacements)')
    else:print('NOT RUN planar regression: prior source absent')
    with (out/'HB-V1_spatial_summary_rev12.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['case','left_weight','left_factor','right_factor','xy_coupling',*labels,'refinement_relative_error']);wr.writerows(allrows)
    print('Actual apparatus strength, individual leg reactions, contact, fatigue: NOT ESTABLISHED')
if __name__=='__main__':main()
