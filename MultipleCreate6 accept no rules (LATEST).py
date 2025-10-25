import pandas as pd
import random
import os

# ==== 作成枚数 ====
num_files = 3
random.seed(42)

# ==== 入力ファイル ====
input_file = "input.csv"
df = pd.read_csv(input_file, dtype=str).fillna("")

# 正解判定を "〇" または "◯" に拡張
df["is_correct"] = df["Answer"].apply(lambda x: True if x in ["〇","◯"] else False)

# ==== exam_chapter_map CSV 自動読み込み ====
rule_folder = "exam_chapter_map"
rule_files = [f for f in os.listdir(rule_folder) if f.endswith(".csv")]
if not rule_files:
    raise FileNotFoundError(f"{rule_folder} フォルダ内に CSV が見つかりません")
rule_path = os.path.join(rule_folder, rule_files[0])
rule_df = pd.read_csv(rule_path, dtype=str).fillna("")

exam_chapter_map = {}
exam_section_rule = {}
for _, row in rule_df.iterrows():
    exam_no = int(row["ExamNo"])
    chapter_list = [x.strip() for x in row["ChapterNoList"].split(",") if x.strip()]
    exam_chapter_map[exam_no] = chapter_list  # 空リストなら全ChapterNo対象
    if "SectionStartWith" in row and row["SectionStartWith"]:
        section_list = [x.strip() for x in row["SectionStartWith"].split(",")]
        exam_section_rule[exam_no] = section_list

# ==== 出力フォルダ作成 ====
os.makedirs("output", exist_ok=True)
all_used_no = set()

# ==== 選択肢マッピング ====
choice_map = {"アイ":1,"アウ":2,"アエ":3,"イウ":4,"イエ":5,"ウエ":6}

# ==== 実行ログ用リスト ====
file_log = [
    {"File": input_file, "Role": "元データ CSV（問題・解答情報）"},
    {"File": rule_path, "Role": "ExamNoごとのChapterNo/Section条件ルール"}
]

# ==== 試験作成ループ ====
for file_idx in range(1, num_files + 1):
    used_no = set()
    exam_rows = []

    for exam_no in range(1, 21):
        target_chapters = exam_chapter_map.get(exam_no, [])
        if not target_chapters:
            # 全ChapterNo対象（空欄や欠損値を除く）
            sub_df = df[df["ChapterNo"].notna() & df["ChapterNo"].astype(str).str.strip().ne("")]
        else:
            # ChapterNo が target_chapters で始まるものを対象
            sub_df = df[df["ChapterNo"].astype(str).str.strip().str.startswith(tuple(target_chapters))]

        # SectionStartWith 条件がある場合
        if exam_no in exam_section_rule:
            starts = exam_section_rule[exam_no]
            sub_df = sub_df[sub_df["SectionNo"].astype(str).str.startswith(tuple(starts))]

        # 使用済み問題を除外
        sub_df = sub_df[~sub_df["No"].isin(all_used_no)]
        sub_df = sub_df[~sub_df["No"].isin(used_no)]

        selected = False
        chosen = pd.DataFrame()
        sections = sub_df["SectionNo"].unique().tolist()
        random.shuffle(sections)
        for sec in sections:
            sec_df = sub_df[sub_df["SectionNo"] == sec]
            corrects = sec_df[sec_df["is_correct"]]
            wrongs = sec_df[~sec_df["is_correct"]]
            if len(corrects) >= 2 and len(wrongs) >= 2:
                c2 = corrects.sample(2)
                w2 = wrongs.sample(2)
                chosen = pd.concat([c2, w2]).sample(frac=1).reset_index(drop=True)
                selected = True
                break

        # ルール破りや不足時はダミー作成
        if not selected:
            all_sub_df = df[~df["No"].isin(all_used_no) & ~df["No"].isin(used_no)]
            corrects = all_sub_df[all_sub_df["is_correct"]]
            wrongs = all_sub_df[~all_sub_df["is_correct"]]
            if len(corrects) >= 2 and len(wrongs) >= 2:
                c2 = corrects.sample(2)
                w2 = wrongs.sample(2)
                chosen = pd.concat([c2, w2]).sample(frac=1).reset_index(drop=True)
                selected = True
            else:
                dummy_questions = ["〇","〇","×","×"]
                chosen = pd.DataFrame({
                    "No":[f"DUMMY{exam_no}_{i}" for i in range(4)],
                    "Question":dummy_questions,
                    "Answer":dummy_questions,
                    "is_correct":[True,True,False,False],
                    "ChapterNo":[0]*4,
                    "SectionNo":[0]*4,
                    "SectionName":["DUMMY"]*4,
                    "Importance":["C"]*4
                })
                selected = True
                print(f"⚠️ File {file_idx} ExamNo {exam_no} はダミー問題を使用")
                file_log.append({"File": f"DUMMY{exam_no}", "Role": f"ダミー問題（File {file_idx} ExamNo {exam_no}）"})

        row = {
            "ExamNo":exam_no,
            "ChapterNo":chosen.iloc[0]["ChapterNo"],
            "SectionNo":chosen.iloc[0]["SectionNo"],
            "SectionName":chosen.iloc[0]["SectionName"],
            "Importance":chosen.iloc[0]["Importance"]
        }

        fixed_labels = ["ア","イ","ウ","エ"]
        for i in range(len(chosen)):
            r = chosen.iloc[i]
            row[f"Q{i+1}_Label"] = fixed_labels[i]
            row[f"Q{i+1}_No"] = r["No"]
            row[f"Q{i+1}_Question"] = r["Question"]
            row[f"Q{i+1}_Answer"] = r["Answer"]
            if not str(r["No"]).startswith("DUMMY"):
                used_no.add(r["No"])
                all_used_no.add(r["No"])

        correct_labels = [fixed_labels[i] for i,r in chosen.iterrows() if r["is_correct"]]
        correct_labels.sort()
        correct_key = "".join(correct_labels)
        row["Choices"] = "1.アイ 2.アウ 3.アエ 4.イウ 5.イエ 6.ウエ"
        row["Correct"] = choice_map.get(correct_key,None)

        exam_rows.append(row)

    output_path = f"output/output{file_idx}.csv"
    pd.DataFrame(exam_rows).to_csv(output_path,index=False,encoding="utf-8-sig")
    print(f"✅ {output_path} 作成完了 ({len(exam_rows)}問)")
    file_log.append({"File": output_path, "Role": f"作成済み試験ファイル（{file_idx}）"})

# ==== 実行ログをコンソール出力 ====
print("\n=== 入出力ファイルと役割一覧 ===")
for f in file_log:
    print(f"- {f['File']} ： {f['Role']}")
