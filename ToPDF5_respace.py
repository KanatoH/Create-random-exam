import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase import pdfmetrics

# ==== フォント登録（日本語対応）====
pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))

# ==== スタイル設定 ====
styles = getSampleStyleSheet()
style_center = ParagraphStyle(
    "centered",
    parent=styles["Normal"],
    fontName="HeiseiMin-W3",
    fontSize=12,
    leading=18,
    alignment=TA_CENTER,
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
    section_name = str(row["SectionName"])

    # SectionNameを空白で分割して最後の要素を取得
    last_token = section_name.strip().split()[-1] if section_name else section_name

    # 問題文
    title = f"問題{exam_no} {section_name} に関する次の記述のうち、正しいものの組合せとして最も適切な番号を一つ選びなさい。なお、別段の定めはないとする。（5点）"
    story.append(Paragraph(title, style_center))
    story.append(Spacer(1, 20))

    # 選択肢（ア〜エ）
    story.append(Paragraph(f"ア．{row['Q1_Question']}", style_center))
    story.append(Spacer(1, 5))
    story.append(Paragraph(f"イ．{row['Q2_Question']}", style_center))
    story.append(Spacer(1, 5))
    story.append(Paragraph(f"ウ．{row['Q3_Question']}", style_center))
    story.append(Spacer(1, 5))
    story.append(Paragraph(f"エ．{row['Q4_Question']}", style_center))
    story.append(Spacer(1, 25))

    # === 選択肢番号 ===
    # &nbsp; で強制的に空白を広げる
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
print("✅ exam.pdf を出力しました（スペース拡大版・中央揃え）")
