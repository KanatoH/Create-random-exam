import pandas as pd
import random

# CSV読み込み
df = pd.read_csv("input.csv")

# 正誤フラグ変換
df["is_correct"] = df["Answer"].apply(lambda x: True if x == "〇" else False)

# 出力リスト
exam_rows = []

# セクション単位で処理
sections = df["SectionNo"].unique().tolist()
random.shuffle(sections)  # セクション順はランダムに

exam_count = 0
used_no = set()

for sec in sections:
    sec_df = df[df["SectionNo"] == sec]
    corrects = sec_df[sec_df["is_correct"] == True]
    wrongs = sec_df[sec_df["is_correct"] == False]

    # 2正2誤の組み合わせが作れるか確認
    if len(corrects) < 2 or len(wrongs) < 2:
        continue

    # 複数作りたいならループ
    while len(corrects) >= 2 and len(wrongs) >= 2 and exam_count < 20:
        c2 = corrects.sample(2)
        w2 = wrongs.sample(2)

        chosen = pd.concat([c2, w2]).sample(frac=1).reset_index(drop=True)
        chosen["Label"] = ["ア", "イ", "ウ", "エ"]

        row = {
            "ExamNo": exam_count + 1,
            "SectionNo": sec,
            "SectionName": chosen.iloc[0]["SectionName"],
            "Importance": chosen.iloc[0]["Importance"],
        }

        for i, r in enumerate(chosen.itertuples(), start=1):
            row[f"Q{i}_No"] = r.No
            row[f"Q{i}_Label"] = r.Label
            row[f"Q{i}_Question"] = r.Question
            row[f"Q{i}_Answer"] = r.Answer

            used_no.add(r.No)

        row["Choices"] = "1.アイ 2.アウ 3.アエ 4.イウ 5.イエ 6.ウエ"

        exam_rows.append(row)
        exam_count += 1

        # 使った問題を除外
        corrects = corrects[~corrects["No"].isin(c2["No"])]
        wrongs = wrongs[~wrongs["No"].isin(w2["No"])]

    if exam_count >= 20:
        break

# 出力
output = pd.DataFrame(exam_rows)
output.to_csv("output.csv", index=False, encoding="utf-8-sig")

print(f"✅ 完成: output.csv（{exam_count}問）")
