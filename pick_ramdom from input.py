import pandas as pd

# 入力ファイル
input_file = "input.csv"
df = pd.read_csv(input_file, dtype=str)

# ランダムに10行抽出（件数は調整可能）
sample_df = df.sample(n=min(10, len(df)), random_state=42)

# 出力
output_file = "input_pick_random.csv"
sample_df.to_csv(output_file, index=False, encoding="utf-8-sig")

print(f"✅ ランダムサンプルを {output_file} に出力しました")
