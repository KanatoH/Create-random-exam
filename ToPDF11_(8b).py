import pandas as pd
import re
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

# ==== フォント登録（明朝体）====
pdfmetrics.registerFont(TTFont("MSMincho", "msmincho.ttc"))

# ==== スタイル設定 ====
styles = getSampleStyleSheet()
style_center = ParagraphStyle(
    "centered",
    parent=styles["Normal"],
    fontName="MSMincho",  
    fontSize=10,          
    leading=14,           
    alignment=TA_CENTER,
)
style_left = ParagraphStyle(
    "lefted",
    parent=styles["Normal"],
    fontName="MSMincho",
    fontSize=10,
    leading=14,
    alignment=TA_LEFT,
)

# ==== CSV読み込み ====
df = pd.read_csv("output.csv")

# ==== PDF準備 ====
doc = SimpleDocTemplate(
    "exam.pdf",
    pagesize=A4,
    rightMargin=40,
    leftMargin=40,
    topMargin=60,
    bottomMargin=40,
)

story = []

# ==== ページごとに出力 ====
for _, row in df.iterrows():
    exam_no = int(row["ExamNo"])
    section_name_full = str(row["SectionName"]).strip()

    # SectionNameの最後の要素を取得
    last_section_name = re.split(r"[ /,-]", section_name_full)[-1] if section_name_full else section_name_full

    # タイトル
    title = f"問題{exam_no}&nbsp;&nbsp;&nbsp;{last_section_name}に関する次の記述のうち、正しいものの組合せとして最も適切な番号を一つ選びなさい。なお、別段の定めはないとする。（5点）"
    story.append(Paragraph(title, style_center))
    story.append(Spacer(1, 28))  # タイトルと問題の間：2行分空行

    # ==== 問題をTableで揃える ====
    data = [
        ["ア．", row["Q1_Question"]],
        ["イ．", row["Q2_Question"]],
        ["ウ．", row["Q3_Question"]],
        ["エ．", row["Q4_Question"]],
    ]
    table = Table(data, colWidths=[20, 450])  # 1列目ラベル幅20pt, 2列目問題文450pt
    table.setStyle(TableStyle([
        ("FONTNAME", (0,0), (-1,-1), "MSMincho"),
        ("FONTSIZE", (0,0), (-1,-1), 10),
        ("ALIGN", (0,0), (0,-1), "LEFT"),      # ラベル列左寄せ
        ("ALIGN", (1,0), (1,-1), "LEFT"),      # 問題文列左寄せ
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    story.append(table)

    # 問題と選択肢の間：2行分空行
    story.append(Spacer(1, 28))

    # 選択肢
    choice_text = (
        "1．アイ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "2．アウ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "3．アエ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "4．イウ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "5．イエ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "6．ウエ"
    )
    story.append(Paragraph(choice_text, style_center))

    # 改ページ
    story.append(PageBreak())

# ==== PDF出力 ====
doc.build(story)
print("✅ exam.pdf を出力しました（Tableでアウエ位置揃え済み・明朝体）")
