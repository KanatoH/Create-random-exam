import csv

# 入力ファイル
input_csv = "input0.csv"
# Noリスト
no_file = "no.txt"
# 出力ファイル
output_csv = "input.csv"

# no.txt の値をセットとして読み込む（高速検索用）
with open(no_file, "r", encoding="utf-8") as f:
    no_set = set(line.strip() for line in f if line.strip())

# input0.csv を読み込み、Noが no_set に含まれる行だけ抽出
with open(input_csv, "r", encoding="utf-8", newline="") as f_in, \
     open(output_csv, "w", encoding="utf-8", newline="") as f_out:

    reader = csv.DictReader(f_in)
    writer = csv.DictWriter(f_out, fieldnames=reader.fieldnames)
    writer.writeheader()

    for row in reader:
        if row["No"] in no_set:
            writer.writerow(row)
