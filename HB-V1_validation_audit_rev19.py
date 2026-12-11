"""Postprocess archived results; literature comparison, not apparatus validation."""
from pathlib import Path
import csv, hashlib, math
from collections import defaultdict
P=Path(__file__).resolve().parent

def read(n):
    with (P/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def groups(rows):
    d=defaultdict(list)
    for r in rows:d[r['case']].append(r)
    return d

def write(n,rows):
    with (P/n).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

g=9.80665; ref=3281.5/(65.4*g); out=[]; logs=[]
for rev,filename,expected in [(10,'HB-V1_giant_swing_timeseries_rev10.csv',18005),(12,'HB-V1_spatial_timeseries_rev12.csv',10005)]:
    rows=read(filename); assert len(rows)==expected
    for case,rs in groups(rows).items():
        def force(r):return math.hypot(*[float(r[k]) for k in (['force_y_N','force_z_N'] if rev==10 else ['hand_x_N','hand_y_N','hand_z_N'])])
        peak=max(rs,key=force); F=force(peak); T=float(rs[-1]['time_s']); ratio=F/(70*g)
        assert abs(float(rs[-1]['angle_deg'])-360)<1e-6
        assert all(float(b['time_s'])>float(a['time_s']) for a,b in zip(rs,rs[1:]))
        if rev==10: assert max(abs(force(r)-float(r['force_total_N'])) for r in rs)<1e-8
        out.append(dict(revision=rev,case=case,samples=len(rs),peak_N=F,peak_bodyweights=ratio,peak_angle_deg=float(peak['angle_deg']),duration_s=T,ratio_difference_pct=100*(ratio/ref-1),duration_difference_pct=100*(T/1.7-1),status='REFERENCE_ONLY'))
    logs.append(f'PASS rev{rev}: {len(rows)} samples; force norm, time order, full turn; SHA256 {hashlib.sha256((P/filename).read_bytes()).hexdigest()}')
old={r['case']:r for r in read('HB-V1_spatial_summary_rev12.csv')}
for r in out:
    if r['revision']==12: assert abs(r['peak_N']-float(old[r['case']]['peak_hand_N']))<1e-8
logs.append('PASS rev12 peak force matches summary for all 5 cases')
rows=read('HB-V1_bidirectional_traces_rev18.csv'); old={r['case']:r for r in read('HB-V1_bidirectional_summary_rev18.csv')};assert len(rows)==4004
for case,rs in groups(rows).items():
    F=max(math.hypot(*[float(r[k]) for k in ['fx_abstract','fy_abstract','fz_abstract']]) for r in rs)
    assert abs(F-float(old[case]['peak_force_abstract']))<1e-8
logs.append('PASS rev18 4004 samples; peak norms match summary; dimensionless, excluded from physical comparison')
for line in (P/'HB-V1_bidirectional_validation_rev18.txt').read_text().splitlines():
    if ' SHA256 ' in line:
        name,h=line.split(' SHA256 ');assert hashlib.sha256((P/name).read_bytes()).hexdigest()==h
        logs.append('PASS dependency hash '+name)
write('HB-V1_reference_comparison_rev19.csv',out)
logs.append('NOT RUN: original solver rerun, physical apparatus tests, raw experimental waveform comparison, independent validation')
(P/'HB-V1_validation_audit_rev19.txt').write_text('\n'.join(logs)+'\n')
print(*logs,sep='\n');print(*out,sep='\n')
