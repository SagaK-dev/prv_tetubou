from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.lib.colors import HexColor
from pathlib import Path
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))
p=Path('/mnt/data/HB-V1_frame_review_rev16.pdf'); c=canvas.Canvas(str(p),pagesize=A4); w,h=A4
F='HeiseiKakuGo-W5'; ink=HexColor('#203047'); gray=HexColor('#536373')
def text(x,y,s,size=10):
 c.setFillColor(ink); c.setFont(F,size); c.drawString(x,y,s)
def head(n,title):
 text(42,800,'HB-V1  /  Rev.0.16  /  2026-12-11',10); text(42,765,title,21); c.setStrokeColor(ink); c.line(42,749,553,749)
 c.setFillColor(gray); c.setFont(F,9); c.drawString(42,30,'参考解析・施工使用不可  |  実機未検証'); c.drawRightString(553,30,f'{n} / 2')
def lines(y,ss):
 for s in ss: text(42,y,s,10); y-=20
 return y
def table(y,heads,rows,widths):
 x=42; c.setFillColor(HexColor('#e9eef3')); c.rect(x,y-22,sum(widths),22,fill=1,stroke=0)
 for a,ww in zip(heads,widths): text(x+6,y-15,a,9); x+=ww
 y-=22
 for row in rows:
  x=42
  for a,ww in zip(row,widths): text(x+6,y-16,str(a),9); x+=ww
  c.setStrokeColor(HexColor('#dce2e7')); c.line(42,y-23,42+sum(widths),y-23); y-=23
 return y
head(1,'三次元梁構造・数値検証')
lines(722,['目的：四本支柱の梁要素組立と反力計算を検証する。','既存の Rev.0.9 の梁要素コードを再実行し、全体行列を組み立てた。','全定数は任意の無次元検証値。実機の寸法、材質、設計荷重ではない。'])
# diagram
pnts=[(118,458),(223,402),(364,505),(469,449),(174,614),(420,661),(297,637)]
c.setStrokeColor(gray); c.setLineWidth(3)
for i,j in [(0,4),(1,4),(2,5),(3,5),(4,6),(6,5)]: c.line(*pnts[i],*pnts[j])
for i,(x,y) in enumerate(pnts):
 c.setFillColor(ink); c.circle(x,y,4,fill=1,stroke=0); text(x+7,y+8,'N'+str(i+1),9)
text(42,381,'7節点・6梁要素（初期モデル）／各節点6自由度',11)
y=table(350,['条件','X方向','Y方向','Z方向'],[['固定支持','0.011257','0.005651','0.002900'],['ピン支持','0.020343','0.015067','0.006417'],['変位比','1.81','2.67','2.21']],[160,117,117,117])
lines(y-24,['単位荷重方向の変位：無次元値。実機の変位（mm）ではない。','18ケースのメッシュ比較、6線形性確認、2対称性確認：合格。','最大メッシュ相対差：3.801e-13／最大残差：5.081e-13。','支持条件を変えるだけで応答が異なる。実機の境界条件は未確定。'])
c.showPage(); head(2,'設計移行条件・未解決事項')
y=table(721,['ID','必要な証拠','状態'],[['D01','敷地実測・安全領域','未取得'],['D02','地盤・固定部の性能','未取得'],['D03','握り棒の用途適合・疲労特性','未取得'],['D04','接合金具の多軸・繰返し性能','未取得'],['D05','鋼材証明・肉厚・防食','未取得'],['D06','設計荷重・実機解析・限界状態','未取得'],['D07','落下・衝突対策','未取得'],['D08','独立設計審査','未実施']],[55,342,114])
text(42,y-32,'次の工程',14)
lines(y-57,['1. 実測資料から接合・脚部の境界条件を同定する。','2. 支柱とバーの材料、断面、補強配置を承認対象として定義する。','3. 時刻同期した荷重履歴を用い、質量・減衰を含む動的連成を検証する。','4. 実機の座屈・疲労・接合・地盤・落下領域を独立評価する。','5. 全条件の確認まで詳細施工図、加工寸法、発注を保留する。'])
text(42,295,'検証と妥当性確認の区別',14)
lines(270,['本解析は数値検証のみ。実測値との比較は未実施。','ASME V&V 10（2019）公開概要を方法論の参考とした。','規格の全文への適合確認や競技器具の認証は実施していない。','実機の施工・使用承認：HOLD。'])
text(42,163,'再現用ファイル',12)
lines(140,['HB-V1_frame_benchmark_rev16.py（Rev.0.9コードに依存）','HB-V1_frame_benchmark_results_rev16.csv','HB-V1_frame_validation_rev16.txt'])
c.save()
