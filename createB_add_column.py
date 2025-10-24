import pandas as pd

# CSV 読み込み
df = pd.read_csv("output.csv")

# SectionName の最後の要素を抽出して新しいカラム 'LastSectionName' を追加
def get_last_section_name(section_name):
    if pd.isna(section_name):
        return ""
    # 半角空白で分割して最後の要素を返す
    return section_name.strip().split()[-1]

df['LastSectionName'] = df['SectionName'].apply(get_last_section_name)

# 新しいカラムを Importance の前に移動
cols = df.columns.tolist()
# SectionName の後ろ、Importance の前に挿入
section_index = cols.index('SectionName')
importance_index = cols.index('Importance')
# 'LastSectionName' を挿入位置に移動
cols.insert(importance_index, cols.pop(cols.index('LastSectionName')))
df = df[cols]

# CSV 出力（上書き可）
df.to_csv("output_with_last_section.csv", index=False)
print("✅ output_with_last_section.csv を出力しました")
