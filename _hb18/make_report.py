from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
root=Path('/mnt/data'); tmp=root/'_hb18'
rows=list(csv.DictReader((root/'HB-V1_bidirectional_traces_rev18.csv').open()))
for field,label,name in [('theta_deg','Rotation angle (deg)','angle'),('energy_abstract','Mechanical energy (abstract)','energy')]:
    fig,ax=plt.subplots(figsize=(7,2.5));
    for case in dict.fromkeys(r['case'] for r in rows):
        x=[r for r in rows if r['case']==case]; ax.plot([float(r['time_abstract']) for r in x],[float(r[field]) for r in x],label=case)
    ax.set(xlabel='Abstract time',ylabel=label); ax.grid(alpha=.2); ax.legend(fontsize=7,loc='best'); fig.tight_layout(); fig.savefig(tmp/(name+'.png'),dpi=160);plt.close(fig)
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))
c=canvas.Canvas(str(root/'HB-V1_bidirectional_report_rev18.pdf'),pagesize=A4); W,H=A4
c.setTitle('HB-V1 Rev.0.18 Bidirectional benchmark')
def line(t,x,y,size=10): c.setFont('HeiseiKakuGo-W5',size); c.setFillColor(colors.HexColor('#172a3e'));c.drawString(x,y,t)
def header(page,title):
    c.setFillColor(colors.HexColor('#17334c'));c.rect(0,H-65,W,65,fill=1,stroke=0);c.setFont('HeiseiKakuGo-W5',18);c.setFillColor(colors.white);c.drawString(35,H-39,title)
    line('HB-V1 / Rev.0.18  |  2026-12-11  |  無次元数値検証・施工使用不可',35,H-85,10);line(f'{page} / 2',530,25,9)
def para(lines,y):
    for s in lines: line(s,35,y);y-=17
header(1,'人体・三次元梁構造 双方向連成解析')
line('01  解析条件と結果',35,720,14)
para(['Rev.0.17の三次元梁・質量行列を再利用し、人体回転を同時に積分。','全モードを保持。各部材2分割、DOP853、時間刻み上限0.01 / 0.005。','人体と梁の連成パラメータは任意の無次元値であり、実機の値ではない。','質量1.5、重心距離0.6、慣性半径0.25、重力1、初期角速度1.4。','静的重力釣合いからの変位を用い、関節駆動・接触離脱は含まない。'],698)
cols=[35,210,278,350,420,490]; labels=['ケース','終了角度','時間','最大力','最大変位','自由度'];c.setFillColor(colors.HexColor('#e7edf3'));c.rect(30,574,535,22,fill=1,stroke=0)
for x,t in zip(cols,labels):line(t,x,581,9)
sumrows=list(csv.DictReader((root/'HB-V1_bidirectional_summary_rev18.csv').open()))
for i,r in enumerate(sumrows):
    y=555-i*23; vals=[r['case'],f"{float(r['end_angle_deg']):.2f}",f"{float(r['duration_abstract']):.3f}",f"{float(r['peak_force_abstract']):.3f}",f"{float(r['peak_pivot_displacement_abstract']):.4f}",r['dof']]
    for x,t in zip(cols,vals):line(t,x,y,9)
line('角度以外の数値は無次元。最大値は1001出力点で抽出した参考値。',35,462,9)
c.drawImage(str(tmp/'angle.png'),35,220,width=525,height=188,mask='auto')
para(['ピン支持・減衰ありの条件では約299度で角速度がゼロとなった。','これは仮想モデルの結果であり、実際の技の成否を予測するものではない。','実機の荷重、変位、固有振動数、施工寸法および許容荷重は未確定。'],180)
c.showPage();header(2,'数値検証・実機への移行条件')
line('02  検証結果',35,720,14)
para(['4条件で積分を実施し、終了イベントの一致を確認。','剛体極限の角速度二乗と解析解の最大絶対誤差：1.821e-14。','エネルギー収支（散逸を含む）最大相対誤差：2.574e-13。','モード座標での力の釣合い最大残差：3.254e-15。','刻み上限半減・許容誤差変更時の主要指標最大相対差：7.919e-08。'],698)
c.drawImage(str(tmp/'energy.png'),35,407,width=525,height=188,mask='auto')
line('03  未解決事項と承認条件',35,380,14)
para(['実測した材料・接合部・地盤性能、実際の補強配置は未取得。','人体は剛体1自由度。肩・股関節、二手の荷重分配、軸方向動作は未モデル化。','無次元モデルの検証は物理的妥当性確認や実機の耐力評価ではない。','Rev.0.19：実機入力資料の取得、モデル校正、独立した妥当性確認。','実機の構造解析・施工・人体使用は承認しない。'],355)
line('成果物：Pythonコード、要約CSV、時系列CSV、検証ログ。',35,215,10)
line('参考：Yeadon & Hiley (2000), Human Movement Science 19, 153–173.',35,192,9)
line('https://doi.org/10.1016/S0167-9457(00)00008-7',35,176,9)
c.save()
