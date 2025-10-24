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
    fontName="MSMincho",
    fontSize=10,
    leading=14,
    alignment=TA_CENTER,
)

# ==== CSV読み込み ====
df = pd.read_csv("output.csv")

# ==== 互換漢字マッピング読み込み ====
# compat_map.csv 例:
# compat,standard
# ⾒,見
# 﨑,崎
# 神,神
map_df = pd.read_csv("compat_map.csv")
mapping = dict(zip(map_df['compat'], map_df['standard']))

# ==== 文字置換関数 ====
def replace_compat(text):
    if not isinstance(text, str):
        return text
    return "".join(mapping.get(c, c) for c in text)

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
    title = replace_compat(title)
    story.append(Paragraph(title, style_center))

    # タイトルと問題の間：2行分空行
    story.append(Spacer(1, 28))

    # 問題（ア〜エ）
    for key in ["Q1_Question", "Q2_Question", "Q3_Question", "Q4_Question"]:
        q_text = replace_compat(row[key])
        prefix = {"Q1_Question":"ア", "Q2_Question":"イ", "Q3_Question":"ウ", "Q4_Question":"エ"}[key]
        story.append(Paragraph(f"{prefix}．{q_text}", style_center))
        story.append(Spacer(1, 5))

    # 問題と選択肢の間：2行分空行
    story.append(Spacer(1, 28))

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
print("✅ exam.pdf を出力しました（互換漢字自動置換済・明朝体・例外登録不要）")
