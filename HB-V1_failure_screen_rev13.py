"""Rev.13: post-process hypothetical Rev.12 loads, not a capacity or life calculation."""
from pathlib import Path
import csv, hashlib
import numpy as np
P=Path(__file__).resolve().parent
src=P/'HB-V1_spatial_timeseries_rev12.csv'
summary=P/'HB-V1_spatial_summary_rev12.csv'
with src.open() as f: rows=list(csv.DictReader(f))
with summary.open() as f: baseline={r['case']:r for r in csv.DictReader(f)}
res=[]
for case in baseline:
    rr=[r for r in rows if r['case']==case]
    t=np.array([float(r['time_s']) for r in rr]); ang=np.array([float(r['angle_deg']) for r in rr]); assert len(t)==2001 and np.all(np.diff(t)>0) and abs(ang[-1]-360)<1e-8
    vec=lambda name: np.array([[float(r[f'{name}_{a}_N']) for a in 'xyz'] for r in rr])
    hand,bar,left,right=[vec(n) for n in ('hand','bar_to_frame','ground_left','ground_right')]
    total=left+right
    for v,key in [(hand,'peak_hand_N'),(left,'peak_left_ground_N'),(right,'peak_right_ground_N'),(total,'peak_net_ground_N')]:
        assert np.isclose(np.linalg.norm(v,axis=1).max(),float(baseline[case][key]),rtol=1e-10)
    for name,v in [('hand',hand),('bar_to_frame',bar),('ground_left',left),('ground_right',right),('ground_total',total)]:
        assert np.isfinite(v).all()
        for j,a in enumerate('xyz'):
            x=v[:,j]; lo=x.min(); hi=x.max(); res.append([case,name,a,lo,hi,hi-lo,ang[x.argmin()],ang[x.argmax()],x[-1]-x[0]])
with (P/'HB-V1_force_ranges_rev13.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['case','interface','axis','min_N','max_N','range_N','angle_min_deg','angle_max_deg','end_minus_start_N']);w.writerows(res)
# Mirror test, label swap (x/y/z unchanged by model's label swap)
a={(r[1],r[2]):r[3:] for r in res if r[0]=='spatial'}; b={(r[1],r[2]):r[3:] for r in res if r[0]=='mirror'}
for key,val in a.items():
    interface,axis=key; other={'ground_left':'ground_right','ground_right':'ground_left'}.get(interface,interface)
    assert np.allclose(val,b[other,axis],atol=1e-7,rtol=1e-8)
print('input sha256',hashlib.sha256(src.read_bytes()).hexdigest()); print('PASS 5 cases, 10005 records, 20 peak checks, 15 mirror checks; 75 component ranges')
for r in res:
    if r[0] in ['symmetric','spatial'] and r[1] in ['hand','ground_left','ground_right']:
        print(r[0],r[1],r[2],*[round(x,2) for x in r[3:6]])
print('NOT ESTABLISHED: member stress, buckling capacity, fatigue life, clamp slip, individual foot uplift, corrosion rate')
