from pathlib import Path
import importlib.util, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
R=Path('/mnt/data'); D=R/'_hb17'
spec=importlib.util.spec_from_file_location('dyn',R/'HB-V1_dynamic_benchmark_rev17.py'); d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
fig=plt.figure(figsize=(8,3.0),layout='constrained')
for k,base in enumerate(('fixed','pinned')):
    ax=fig.add_subplot(1,2,k+1,projection='3d'); p,free,vals,V,B,*_=d.matrices(4,base); u=np.zeros(6*len(p)); u[free]=V[:,0]; u=u.reshape(-1,6)[:,:3]; u*=.35/np.max(np.linalg.norm(u,axis=1)); q=p+u; idx=len(d.f.points)
    for i,j in d.f.links:
        ch=[i]+list(range(idx,idx+3))+[j];idx+=3
        ax.plot(*p[ch].T,color='#9aa4ad',ls='--',lw=1);ax.plot(*q[ch].T,color='#1e638d',lw=2)
    ax.set(xlabel='X',ylabel='Y',zlabel='Z',title=f'{base}: mode 1, omega*={np.sqrt(vals[0]):.3f}');ax.set_box_aspect((2,2,1.5));ax.view_init(20,-58)
fig.savefig(D/'modes.png',dpi=160);plt.close(fig)
tr=pd.read_csv(R/'HB-V1_dynamic_traces_rev17.csv');fig,ax=plt.subplots(figsize=(8,2.8),layout='constrained')
for base in ('fixed','pinned'):
    a=tr[(tr.base==base)&(tr.modal_damping_ratio==.03)];ax.plot(a.time_abstract,np.linalg.norm(a[['ux','uy','uz']],axis=1),label=base)
ax.set(xlabel='Abstract time',ylabel='Displacement norm (abstract)');ax.grid(alpha=.2);ax.legend();fig.savefig(D/'response.png',dpi=160);plt.close(fig)
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'));font='HeiseiKakuGo-W5'; c=canvas.Canvas(str(R/'HB-V1_dynamic_report_rev17.pdf'),pagesize=A4); W,H=A4
navy=HexColor('#17354c');gray=HexColor('#53626c');red=HexColor('#9b4628')
def txt(x,y,s,sz=10,col=navy):c.setFont(font,sz);c.setFillColor(col);c.drawString(x,y,s)
def head(page,title):
    txt(42,805,'HB-V1 / Rev.0.17    数値検証報告書',10,gray);txt(42,777,title,20);c.setStrokeColor(navy);c.line(42,765,553,765);txt(42,45,'参考解析・無次元モデル・施工使用不可',10,red);txt(520,45,f'{page} / 2',10,gray)
def lines(y,ss):
    for s in ss:txt(42,y,s,10);y-=17
    return y
def table(y,headers,rows,widths):
    x=42; c.setFillColor(navy);c.rect(x,y-22,sum(widths),22,fill=1,stroke=0)
    for h,w in zip(headers,widths):txt(x+6,y-15,h,9,HexColor('#ffffff'));x+=w
    y-=22
    for k,row in enumerate(rows):
        x=42;c.setFillColor(HexColor('#edf2f5' if k%2==0 else '#ffffff'));c.rect(x,y-23,sum(widths),23,fill=1,stroke=0)
        for v,w in zip(row,widths):txt(x+6,y-15,str(v),9);x+=w
        y-=23
    return y
head(1,'三次元梁構造の固有振動解析')
lines(741,['目的：Rev.0.16の検証用梁モデルに整合質量行列と動的解析機能を追加。','条件：任意の無次元材料・形状・質量。実機寸法、Hz、設計荷重には換算不可。','方法：一般化固有値問題 Kφ = ω²Mφ。固定支持とピン支持を比較。'])
m=pd.read_csv(R/'HB-V1_modal_results_rev17.csv'); rows=[]
for _,a in m.iterrows():rows.append(['固定' if a.base=='fixed' else 'ピン',int(a.subdivisions),int(a.dof),*[f'{a[f"omega{i}_abstract"]:.4f}' for i in range(1,4)]])
table(675,['支持','分割数','自由度','ω1*','ω2*','ω3*'],rows,[75,75,75,95,95,95]);txt(42,452,'第1固有振動モード（4分割）',12);c.drawImage(str(D/'modes.png'),42,226,width=510,height=210,preserveAspectRatio=True,anchor='c');lines(206,['破線：初期形状、実線：固有ベクトルを任意倍率で表示。変位量ではない。','質量行列：対称・正定値、剛体並進の総質量を照合。8条件で合格。','最大固有値残差：1.30×10^-14、最大質量直交性誤差：3.60×10^-14。','4→8分割の第1固有角振動数差：固定約0.113%、ピン約0.038%。','モード形状の追跡や実機測定との比較は未実施。']);c.showPage()
head(2,'時系列荷重に対する動的応答')
lines(741,['Rev.0.12の対称ケース2,001点から荷重波形のみを抽出。','合力最大値を1、解析時間を4に正規化。実際の荷重・秒は転用しない。','初期静的平衡、全モード保持、Newmark平均加速度法で積分。'])
a=pd.read_csv(R/'HB-V1_dynamic_results_rev17.csv');rows=[]
for _,r in a.iterrows():rows.append(['固定' if r.base=='fixed' else 'ピン',f'{r.modal_damping_ratio*100:.0f}%',f'{r.peak_norm:.6f}',f'{r.time_refinement_relative_difference:.2e}'])
table(675,['支持条件','減衰比（仮定）','最大変位ノルム*','時間刻み相対差'],rows,[95,125,145,145]);txt(42,502,'減衰比3%での応答波形',12);c.drawImage(str(D/'response.png'),42,288,width=510,height=202,preserveAspectRatio=True,anchor='c')
lines(266,['6条件の時間刻み比較：最大相対差 1.307×10^-5。','独立単自由度振動子：解析解との差 2.639×10^-6、エネルギー誤差 1.110×10^-14。','荷重は一方向入力。人体の運動への構造応答のフィードバックなし。','未確認：実機固有振動数、共振、接合部の滑り、地盤性能、疲労、使用安全性。','次工程：双方向連成の数値検証。実機解析への移行には実測データと独立審査が必要。']);c.save()
