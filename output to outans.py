import pandas as pd
import os
from glob import glob

# 入出力ディレクトリ
input_dir = "output"
output_dir = "output for answer"

# 出力ディレクトリがなければ作成
os.makedirs(output_dir, exist_ok=True)

# 対象のカラム
columns_to_extract = [
    "ExamNo", "Correct", "Q1_No", "Q2_No", "Q3_No", "Q4_No",
    "ChapterNo", "SectionNo", "SectionName"
]

# Output配下のCSVファイルをすべて取得
csv_files = sorted(glob(os.path.join(input_dir, "*.csv")))

# 各CSVを処理
for idx, file_path in enumerate(csv_files, start=1):
    try:
        df = pd.read_csv(file_path, dtype=str)
        df_out = df[columns_to_extract]
    except Exception as e:
        print(f"⚠️ {file_path} の処理中にエラー: {e}")
        continue

    out_name = f"outans{idx}.csv"
    out_path = os.path.join(output_dir, out_name)

    df_out.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"✅ 出力完了: {out_path}")

print("🎉 すべてのCSVを処理しました。")
