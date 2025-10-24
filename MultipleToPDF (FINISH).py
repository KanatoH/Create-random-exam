import pandas as pd
import re
import os
from glob import glob
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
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

# ==== 出力フォルダ作成 ====
os.makedirs("exam", exist_ok=True)

# ==== input/output CSV一覧取得 ====
csv_files = sorted(glob("output/*.csv"))

# ==== ファイルごとにPDF作成 ====
for idx, csv_file in enumerate(csv_files, start=1):
    df = pd.read_csv(csv_file)
    
    story = []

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

        # ==== 問題（ラベルも文字列の一部） ====
        labels = ["ア．", "イ．", "ウ．", "エ．"]
        for i, key in enumerate(["Q1_Question", "Q2_Question", "Q3_Question", "Q4_Question"]):
            text = str(row[key])
            label = labels[i]

            # 1行目は38文字、残りは39文字ごと
            if len(text) > 38:
                first_line = text[:38]
                rest = text[38:]
                rest_wrapped = textwrap.wrap(rest, width=39)
                # 2行目以降に2文字分インデント
                rest_wrapped = ["&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;" + line for line in rest_wrapped]
                wrapped_text = first_line + ("\n" + "\n".join(rest_wrapped) if rest_wrapped else "")
            else:
                wrapped_text = text

            final_text = f"&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;{label}{wrapped_text}"  # ラベルも文字列の一部
            story.append(Paragraph(final_text, style_left))
            story.append(Spacer(1, 5))  # 問間の少しの空白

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
    pdf_path = f"exam/exam{idx}.pdf"
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        rightMargin=40,
        leftMargin=75,
        topMargin=60,
        bottomMargin=40,
    )
    doc.build(story)
    print(f"✅ {pdf_path} を出力しました（{csv_file} ベース）")
