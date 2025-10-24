import pandas as pd
import pdfkit
import re

# ==== CSV読み込み ====
df = pd.read_csv("output.csv")

# ==== HTML本文作成 ====
html_content = """
<html>
<head>
<meta charset="utf-8">
<style>
body {
    font-family: "MS Mincho", "Noto Serif CJK JP", serif;
    font-size: 10pt;
    text-align: center;
}
p.title {
    margin-bottom: 28px; /* タイトルと問題の間：2行分 */
}
p.question {
    margin: 5px 0;        /* 問題間の小間隔 */
}
p.choices {
    margin-top: 28px;     /* 問題と選択肢の間：2行分 */
}
</style>
</head>
<body>
"""

for _, row in df.iterrows():
    exam_no = int(row["ExamNo"])
    section_name_full = str(row["SectionName"]).strip()
    
    # SectionName最後の要素（右端の空白/区切りの手前まで）
    last_section_name = re.split(r"[ /,-]", section_name_full)[-1] if section_name_full else section_name_full
    
    # タイトル
    title_text = f"問題{exam_no}&nbsp;&nbsp;&nbsp;{last_section_name}に関する次の記述のうち、正しいものの組合せとして最も適切な番号を一つ選びなさい。なお、別段の定めはないとする。（5点）"
    html_content += f'<p class="title">{title_text}</p>'
    
    # 問題
    html_content += f'<p class="question">ア．{row["Q1_Question"]}</p>'
    html_content += f'<p class="question">イ．{row["Q2_Question"]}</p>'
    html_content += f'<p class="question">ウ．{row["Q3_Question"]}</p>'
    html_content += f'<p class="question">エ．{row["Q4_Question"]}</p>'
    
    # 選択肢
    choices_text = "1．アイ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;" \
                   "2．アウ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;" \
                   "3．アエ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;" \
                   "4．イウ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;" \
                   "5．イエ&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;" \
                   "6．ウエ"
    html_content += f'<p class="choices">{choices_text}</p>'
    
    # ページ分割
    html_content += '<p style="page-break-after: always;"></p>'

html_content += "</body></html>"

# ==== PDF生成（wkhtmltopdfパス指定） ====
# Windowsでインストールした wkhtmltopdf のパスを指定してください
path_wkhtmltopdf = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
config = pdfkit.configuration(wkhtmltopdf=path_wkhtmltopdf)

pdfkit.from_string(html_content, "exam.pdf", configuration=config)

print("✅ exam.pdf を出力しました（例外登録なし・明朝体・互換漢字対応）")
