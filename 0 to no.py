# 0.csv から No カラムの値を取り出し、no.txt に書き込む
input_file = "0.csv"
output_file = "no.txt"

with open(input_file, "r", encoding="utf-8") as f_in:
    lines = f_in.readlines()

with open(output_file, "w", encoding="utf-8") as f_out:
    # 2行目以降を処理
    for line in lines[1:]:
        # 先頭から最初のカンマまでを取得
        no_value = line.split(",", 1)[0]
        f_out.write(no_value + "\n")
