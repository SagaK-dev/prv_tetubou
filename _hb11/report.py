from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.lib.colors import HexColor
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path('/mnt/data'); temp=p/'_hb11'
d=pd.read_csv(p/'HB-V1_coupled_timeseries_rev11.csv'); d=d[d.case=='middle']; s=pd.read_csv(p/'HB-V1_coupled_summary_rev11.csv')
fig,ax=plt.subplots(figsize=(7.1,2.6));
for name,label in [('hand','Human to bar'),('bar_to_frame','Bar to frame'),('frame_to_ground','Frame to ground')]: ax.plot(d.time_s,np.hypot(d[name+'_y_N'],d[name+'_z_N'])/1000,label=label,linewidth=1.4)
ax.set(xlabel='Time (s)',ylabel='Force magnitude (kN)');ax.grid(alpha=.2);ax.legend(fontsize=8,loc='upper right');fig.tight_layout();fig.savefig(temp/'loads.png',dpi=170);plt.close(fig)
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5')); F='HeiseiKakuGo-W5'; W,H=A4
c=canvas.Canvas(str(p/'HB-V1_coupled_report_rev11.pdf'),pagesize=A4);c.setTitle('HB-V1 Rev.0.11 coupled dynamics')
navy='#17324A'; gray='#53677A'; light='#E9EFF4'; orange='#A35A17'
def txt(x,y,t,size=10,col=navy): c.setFillColor(HexColor(col));c.setFont(F,size);c.drawString(x,y,t)
def lines(y,ls,size=10,step=18):
 for t in ls:txt(42,y,t,size);y-=step
 return y
def head(n,sub):
 txt(42,H-38,'HB-V1  /  ENGINEERING STUDY  /  REV.0.11',10,gray);txt(42,H-70,sub,20);txt(42,H-92,'仮想モデル・施工使用不可・人体使用未承認',11,orange);c.setStrokeColor(HexColor(gray));c.line(42,H-103,W-42,H-103);txt(42,26,'2026-12-11  |  数値解析報告書  |  '+str(n)+' / 2',9,gray)
def section(y,t):txt(42,y,t,13);return y-23
def table(y,rows,widths,fs=9,h=22):
 for i,row in enumerate(rows):
  if i==0 or i%2==0:c.setFillColor(HexColor(light));c.rect(42,y-h+5,sum(widths),h,fill=1,stroke=0)
  x=47
  for a,w in zip(row,widths):txt(x,y-10,str(a),fs);x+=w
  y-=h
 return y-10
head(1,'人体・鉄棒・支持構造の連成解析')
y=section(H-128,'01  モデルと仮定')
y=lines(y,['人体：70 kg、重心距離1.2 m、慣性半径0.48 m、初期角速度2 rad/s。','鉄棒等価質量8 kg、支持構造等価質量35 kg（いずれも仮定）。','回転1自由度＋鉄棒2自由度＋支持構造2自由度の平面連成系。','静的重力釣合い位置を変位の原点とし、ばねと減衰は線形・等方性。','実機の部材・接合部・地盤の特性から同定された数値ではない。'])
y=section(y-8,'02  仮想条件（SI単位）')
y=table(y,[['ケース','鉄棒 k (N/m)','支持 k (N/m)','鉄棒/支持 c (N s/m)'],['低','20,000','40,000','80 / 120'],['中','50,000','100,000','80 / 120'],['高','200,000','400,000','80 / 120'],['無減衰','50,000','100,000','0 / 0']],[85,122,122,180])
y=section(y-6,'03  数値積分結果（各列の最大値は同時刻とは限らない）')
rows=[['条件','周期 s','人体 kN','地盤 kN','棒相対 mm','支持 mm']]
for (_,r),name in zip(s.iterrows(),['低','中','高','無減衰']): rows.append([name,f'{r.duration_s:.3f}',f'{r.peak_hand_N/1000:.3f}',f'{r.peak_ground_N/1000:.3f}',f'{r.max_bar_relative_m*1000:.1f}',f'{r.max_frame_m*1000:.1f}'])
y=table(y,rows,[78,74,89,89,95,84]);y=lines(y-4,['4条件すべて360度回転。最大値は各2,001点の出力時系列から取得。','中剛性では人体荷重の最大が154.6度付近に生じた。','地盤伝達力は全体の合力であり、各脚の反力やアンカー荷重ではない。'],9,17)
c.showPage();head(2,'荷重時系列・検証・移行判定')
y=section(H-128,'04  中剛性モデルの荷重時系列');c.drawImage(str(temp/'loads.png'),42,y-175,width=509,height=175,mask='auto');y-=194
y=section(y,'05  数値検証')
y=table(y,[['項目','結果'],['4条件の時間刻み細分化（2 ms → 1 ms）','最大相対差 1.51E-13'],['エネルギー収支（散逸を含む）','最大相対残差 5.81E-15'],['質点・支持系の力の釣合い','最大残差 1.55E-12 N'],['剛体極限・整合初期条件','3.38954 kN / 理論 3.38959 kN'],['剛体極限・未調整初期条件','不合格：初期過渡 3.67477 kN']],[310,199],9,23)
y=section(y-6,'06  制約と次工程')
y=lines(y,['実機の3D梁、クランプの滑り、地盤の浮上・塑性、人体関節運動は未モデル化。','仮想剛性による結果は、許容荷重・設計荷重・施工寸法を決定する根拠としない。','次工程：メーカー資料、地盤評価、安全領域の取得と独立審査。','入力の根拠が得られるまで、実機解析と詳細設計の承認は保留する。'],9,17)
y=section(y-5,'07  再現方法')
lines(y,['Python / NumPy / SciPy： HB-V1_coupled_rev11.py を実行。','summary・timeseries CSV と validation ログを参照。'],9,17)
c.save()
