import pandas as pd
import random
import os

# ==== 作成枚数 ====
num_files = 3

# ==== 乱数シード（再現性のため固定。毎回変えたい場合はコメントアウト） ====
random.seed(42)

# ==== CSV読み込み ====
df = pd.read_csv("input.csv", dtype=str).fillna("")

# ==== 正誤フラグ変換 ====
df["is_correct"] = df["Answer"].apply(lambda x: True if x == "〇" else False)

# ==== 選択肢マッピング ====
choice_map = {
    "アイ": 1,
    "アウ": 2,
    "アエ": 3,
    "イウ": 4,
    "イエ": 5,
    "ウエ": 6,
}

# ==== ExamNoごとのChapterNo指定ルール ====
exam_chapter_map = {
    1: [10, 11, 12], 2: [10, 11, 12],
    3: [4], 4: [4],
    5: [3], 6: [3],
    7: [5],
    8: [2], 9: [2], 10: [2], 11: [2], 12: [2],
    13: [6], 14: [6],
    15: [7],
    16: [5],
    17: [8], 18: [8],
    19: [13], 20: [13]
}

# ==== 出力フォルダ作成 ====
os.makedirs("output", exist_ok=True)

# ==== ファイルごとに処理 ====
all_used_no = set()  # 複数ファイルで重複しないよう管理

for file_idx in range(1, num_files + 1):
    used_no = set()  # このファイル内で使用済み
    exam_rows = []

    for exam_no in range(1, 21):
        # ルール通りにChapterNo抽出
        target_chapters = exam_chapter_map.get(exam_no, [])
        sub_df = df[df["ChapterNo"].astype(str).isin(map(str, target_chapters))].copy()

        # 特殊条件
        if exam_no == 7:
            sub_df = sub_df[sub_df["SectionNo"].astype(str).str.startswith(("1", "2"))]
        elif exam_no == 16:
            sub_df = sub_df[sub_df["SectionNo"].astype(str).str.startswith("3")]

        # すでに使用済みの問題を除外
        sub_df = sub_df[~sub_df["No"].isin(all_used_no)]
        sub_df = sub_df[~sub_df["No"].isin(used_no)]

        selected = False
        chosen = pd.DataFrame()

        # セクション単位で抽出
        sections = sub_df["SectionNo"].unique().tolist()
        random.shuffle(sections)
        for sec in sections:
            sec_df = sub_df[sub_df["SectionNo"] == sec]
            corrects = sec_df[sec_df["is_correct"] == True]
            wrongs = sec_df[sec_df["is_correct"] == False]

            if len(corrects) >= 2 and len(wrongs) >= 2:
                c2 = corrects.sample(2)
                w2 = wrongs.sample(2)
                chosen = pd.concat([c2, w2]).sample(frac=1).reset_index(drop=True)
                selected = True
                break

        # ルール破りでも見つからない場合
        if not selected:
            all_sub_df = df[~df["No"].isin(all_used_no) & ~df["No"].isin(used_no)]
            corrects = all_sub_df[all_sub_df["is_correct"] == True]
            wrongs = all_sub_df[all_sub_df["is_correct"] == False]
            if len(corrects) >= 2 and len(wrongs) >= 2:
                c2 = corrects.sample(2)
                w2 = wrongs.sample(2)
                chosen = pd.concat([c2, w2]).sample(frac=1).reset_index(drop=True)
                selected = True
            else:
                # ダミー問題作成
                dummy_labels = ["ア", "イ", "ウ", "エ"]
                dummy_questions = ["〇", "〇", "×", "×"]
                chosen = pd.DataFrame({
                    "No": [f"DUMMY{exam_no}_{i}" for i in range(4)],
                    "Question": dummy_questions,
                    "Answer": dummy_questions,
                    "is_correct": [True, True, False, False],
                    "ChapterNo": [0]*4,
                    "SectionNo": [0]*4,
                    "SectionName": ["DUMMY"]*4,
                    "Importance": ["C"]*4
                })
                selected = True
                print(f"⚠️ File {file_idx} ExamNo {exam_no} はダミー問題を使用")

        # ==== 出力行作成 ====
        row = {
            "ExamNo": exam_no,
            "ChapterNo": chosen.iloc[0]["ChapterNo"],
            "SectionNo": chosen.iloc[0]["SectionNo"],
            "SectionName": chosen.iloc[0]["SectionName"],
            "Importance": chosen.iloc[0]["Importance"],
        }

        # 固定ラベルでループ
        fixed_labels = ["ア", "イ", "ウ", "エ"]
        for i in range(len(chosen)):
            r = chosen.iloc[i]
            label_value = fixed_labels[i]

            row[f"Q{i+1}_Label"] = label_value
            row[f"Q{i+1}_No"] = r["No"]
            row[f"Q{i+1}_Question"] = r["Question"]
            row[f"Q{i+1}_Answer"] = r["Answer"]

            if not str(r["No"]).startswith("DUMMY"):
                used_no.add(r["No"])
                all_used_no.add(r["No"])

        # ==== 正解算出 ====
        correct_labels = [fixed_labels[i] for i, r in chosen.iterrows() if r["is_correct"]]
        correct_labels.sort()
        correct_key = "".join(correct_labels)
        correct_number = choice_map.get(correct_key, None)

        row["Choices"] = "1.アイ 2.アウ 3.アエ 4.イウ 5.イエ 6.ウエ"
        row["Correct"] = correct_number

        exam_rows.append(row)

    # ==== 出力 ====
    output_df = pd.DataFrame(exam_rows)
    output_df.to_csv(f"output/output{file_idx}.csv", index=False, encoding="utf-8-sig")
    print(f"✅ output/output{file_idx}.csv 作成完了 ({len(exam_rows)}問)")
