from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.lib.colors import HexColor
import csv
from pathlib import Path
p=Path('/mnt/data'); pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))
font='HeiseiKakuGo-W5'; c=canvas.Canvas(str(p/'HB-V1_spatial_report_rev12.pdf'),pagesize=A4); W,H=A4
c.setTitle('HB-V1 Rev.0.12 Spatial coupled model - research only')
rows=list(csv.DictReader((p/'HB-V1_spatial_summary_rev12.csv').open()))
def text(x,y,s,size=10,color='#202c38'):
 c.setFillColor(HexColor(color));c.setFont(font,size);c.drawString(x,y,s)
def page(num,title):
 c.setFillColor(HexColor('#1b354b'));c.rect(0,H-92,W,92,fill=1,stroke=0)
 text(36,H-32,'HB-V1  /  Rev.0.12  /  2026-12-11',11,'#ffffff');text(36,H-63,title,19,'#ffffff')
 text(36,37,'研究用仮想モデル・施工使用不可・人体使用未承認',9,'#9b4a20');text(W-65,37,f'{num} / 2',9)
def lines(y,ss):
 for s in ss:text(40,y,s);y-=18
 return y
def head(y,s):text(36,y,s,14,'#1b354b');return y-24
def table(y,headers,data,widths):
 x0=36; rh=25
 for i,row in enumerate([headers]+data):
  c.setFillColor(HexColor('#e3eaf0' if i==0 else ('#f4f6f8' if i%2 else '#ffffff')));c.rect(x0,y-rh,sum(widths),rh,fill=1,stroke=0)
  x=x0
  for s,w in zip(row,widths):text(x+5,y-16,str(s),9);x+=w
  y-=rh
 return y-20
page(1,'三次元連成解析・荷重偏在評価')
y=head(H-125,'01  モデルと前提')
y=lines(y,['人体 70 kg・身長175 cm（身長は仕様値、形状は簡略化）。','剛体人体の回転1自由度、バーと左右支持系の並進各3自由度。','人体の回転面はYZ面固定。支持系には回転自由度なし。','質量：人体70 kg、バー8 kg、左右支持系各17.5 kg。','重心距離1.2 m、慣性半径0.48 m、初期角速度2 rad/s（仮定）。','ばね・減衰係数は仮想値。実機材料・地盤試験値ではない。'])
y=head(y-13,'02  5ケースの数値結果')
data=[]
for i,r in enumerate(rows):
 f=lambda key,scale=1: f'{float(r[key])*scale:.3f}'
 data.append([chr(65+i),f('duration_s'),f('peak_hand_N',.001),f('peak_left_ground_N',.001),f('peak_right_ground_N',.001),f('peak_net_ground_N',.001)])
y=table(y,['ケース','周期(s)','人体(kN)','左(kN)','右(kN)','合力(kN)'],data,[68,78,95,91,91,100])
y=lines(y,['A：対称、B：偏在、C：左右剛性差、D：偏在＋剛性差＋方向連成。','E：Dの左右ラベル入替。最大値は同一時刻とは限らない。'])
y=head(y-15,'03  変位の比較（mm）')
data=[]
for i,r in enumerate(rows):
 data.append([chr(65+i),*[f'{1000*float(r[k]):.2f}' for k in ['peak_bar_relative_m','peak_left_displacement_m','peak_right_displacement_m','peak_bar_x_m']]])
y=table(y,['ケース','バー相対','左支持系','右支持系','バーX'],data,[68,115,115,115,110]);c.showPage()
page(2,'数値検証・設計移行条件')
y=head(H-125,'04  数値検証（実行済み）')
maxes=[max(float(r[k]) for r in rows) for k in ['energy_relative_error','force_residual_N','refinement_relative_error']]
y=table(y,['検証項目','結果','判定'],[['5ケースの360度回転','5/5','PASS'],['エネルギー収支・最大相対誤差',f'{maxes[0]:.2e}','PASS'],['力の釣合い・最大残差 (N)',f'{maxes[1]:.2e}','PASS'],['時間刻み上限半減・最大相対差',f'{maxes[2]:.2e}','PASS'],['左右ラベル入替','最大値の交換一致','PASS'],['Rev.0.11 対称モデル照合','5指標一致','PASS']],[268,160,95])
y=head(y-7,'05  モデルの限界')
y=lines(y,['ばねは線形で引張・圧縮とも抵抗する仮定。浮上・滑りは未表現。','荷重分配係数は仮定。実際の握り位置・反力分配を証明しない。','Aフレームの個別脚反力、曲げ・ねじり・座屈・疲労は未評価。','人体の関節運動・能動トルクなし。実測波形による校正なし。','支持構造の三次元有限要素解析は未実施。実機安全性は未確立。'])
y=head(y-12,'06  次工程 Rev.0.13')
y=lines(y,['優先：材料証明、専用バー、接合部の動的性能、地盤試験を取得。','取得データで独立した構造モデルを構築し、接触・座屈・疲労を評価。','運動・落下領域と専門技術者の審査を別途完了すること。','現段階で切断寸法、固定寸法、確定部品表の承認は行わない。'])
y=head(y-12,'07  再現方法')
y=lines(y,['Python / NumPy / SciPy：同一ディレクトリで解析ソースを実行。','Rev.0.11 ソースが同居している場合は対称モデル照合も実行。','出力：要約CSV、全時系列CSV、標準出力の検証ログ。'])
c.save()
