import pandas as pd
import re
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

# ==== フォント登録（明朝体）====
pdfmetrics.registerFont(TTFont("MSMincho", "msmincho.ttc"))

# ==== スタイル設定 ====
styles = getSampleStyleSheet()
style_center = ParagraphStyle(
    "centered",
    parent=styles["Normal"],
    fontName="MSMincho",  # 明朝体
    fontSize=10,          # 小文字サイズ
    leading=14,           # 行間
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
    section_name_full = str(row["SectionName"]).strip()

    # SectionNameの最後の要素を取得（右端の区切り空白まで）
    # 複数の区切り文字に対応する場合は正規表現で分割
    last_section_name = re.split(r"[ /,-]", section_name_full)[-1] if section_name_full else section_name_full

    # タイトル
    title = f"問題{exam_no}&nbsp;&nbsp;&nbsp;{last_section_name}に関する次の記述のうち、正しいものの組合せとして最も適切な番号を一つ選びなさい。なお、別段の定めはないとする。（5点）"
    print(title)
    story.append(Paragraph(title, style_center))

    # タイトルと問題の間：2行分空行
    story.append(Spacer(1, 28))  # 行間14×2

    # 問題（ア〜エ）
    story.append(Paragraph(f"ア．{row['Q1_Question']}", style_center))
    story.append(Spacer(1, 5))
    story.append(Paragraph(f"イ．{row['Q2_Question']}", style_center))
    story.append(Spacer(1, 5))
    story.append(Paragraph(f"ウ．{row['Q3_Question']}", style_center))
    story.append(Spacer(1, 5))
    story.append(Paragraph(f"エ．{row['Q4_Question']}", style_center))

    # 問題と選択肢の間：2行分空行
    story.append(Spacer(1, 28))  # 行間14×2

    # 選択肢番号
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
print("✅ exam.pdf を出力しました（全要件反映・最後の要素抽出済）")
