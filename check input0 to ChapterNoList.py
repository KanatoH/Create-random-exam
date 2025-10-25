import pandas as pd
import re

# CSV読み込み
df = pd.read_csv('input0.csv')

# ChapterNoとChapterNameのユニーク組み合わせ
unique_chapters = df[['ChapterNo', 'ChapterName']].drop_duplicates()

# ソート用の関数
def chapter_sort_key(ch):
    ch_str = str(ch)
    match = re.match(r'(\d+)(?:-(\d+))?', ch_str)
    if match:
        n = int(match.group(1))
        m = int(match.group(2)) if match.group(2) else 0
        return (n, m)
    else:
        return (float('inf'), float('inf'))  # 数字で始まらないものは最後に回す

# ソート実行
unique_chapters = unique_chapters.sort_values('ChapterNo', key=lambda x: x.map(chapter_sort_key))

# CSV出力
unique_chapters.to_csv('chapter_no_list.csv', index=False)
