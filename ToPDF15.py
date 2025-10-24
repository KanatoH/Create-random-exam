import pandas as pd
import re
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
import textwrap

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
    leftMargin=75,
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

    # タイトル生成（60文字ごと改行、2行目以降は左から6文字目開始）
    title_text = f"問題{exam_no}&nbsp;&nbsp;&nbsp;{last_section_name}に関する次の記述のうち、正しいものの組合せとして最も適切な番号を一つ選びなさい。なお、別段の定めはないとする。（5点）"
    title_lines = textwrap.wrap(title_text, width=60)
    for i in range(1, len(title_lines)):
        title_lines[i] = "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;" + title_lines[i]  # 2行目以降インデント
    title_final = "\n".join(title_lines)

    story.append(Paragraph(title_final, style_left))
    story.append(Spacer(1, 28))  # タイトルと問題の間：2行分空行

    # ==== 問題をTableで揃える ====
    data = []
    labels = ["ア．", "イ．", "ウ．", "エ．"]
    for i, key in enumerate(["Q1_Question", "Q2_Question", "Q3_Question", "Q4_Question"]):
        text = str(row[key])

        # 1行目だけ38文字で改行、残りは40文字ごと
        if len(text) > 38:
            first_line = text[:38]
            rest = text[38:]
            rest_wrapped = "\n".join(textwrap.wrap(rest, width=40))
            if rest_wrapped:
                wrapped_text = first_line + "\n" + rest_wrapped
            else:
                wrapped_text = first_line
        else:
            wrapped_text = text

        # ラベル開始位置を右に1文字分空白
        data.append([f" {labels[i]}", wrapped_text])

    table = Table(data, colWidths=[30, 440])  # ラベル列30pt, 問題文列440pt
    table.setStyle(TableStyle([
        ("FONTNAME", (0,0), (-1,-1), "MSMincho"),
        ("FONTSIZE", (0,0), (-1,-1), 10),
        ("ALIGN", (0,0), (0,-1), "LEFT"),
        ("ALIGN", (1,0), (1,-1), "LEFT"),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 26),  # ← 2文字分右にずらす
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]))
    story.append(table)

    # 問題と選択肢の間：2行分空行
    story.append(Spacer(1, 28))

    # 選択肢
    choice_text = (
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "1．アイ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "2．アウ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "3．アエ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "4．イウ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "5．イエ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "6．ウエ"
    )
    story.append(Paragraph(choice_text, style_left))

    # 改ページ
    story.append(PageBreak())

# ==== PDF出力 ====
doc.build(story)
print("✅ exam.pdf を出力しました（問1行目38文字で改行・明朝体）")
