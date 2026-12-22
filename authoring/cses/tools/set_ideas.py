"""把題解 md 的「### 解題思路」段換成另一個檔案的內容，其餘段落保證一字不變。

用法：python -I tools/set_ideas.py <題解 md> <新的解題思路檔>
新的解題思路檔只放段落內容（不含「### 解題思路」標題）。替換後重新解析，
題名、標籤、題目敘述、測資範圍、範例、AC 程式任何一處不同就還原並報錯。
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mdparse import parse_problem, read_text  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


def main():
    md, src = sys.argv[1], sys.argv[2]
    old = read_text(md)
    new_ideas = read_text(src).strip('\n')
    lines = old.split('\n')
    try:
        s = lines.index('### 解題思路')
        e = lines.index('### AC 程式')
    except ValueError:
        print('找不到「### 解題思路」或「### AC 程式」')
        return 1
    out = '\n'.join(lines[:s + 1] + [new_ideas, ''] + lines[e:])
    a, b = parse_problem(old), parse_problem(out)
    for k in ('name', 'tags', 'statement', 'ranges', 'samples', 'code'):
        if a[k] != b[k]:
            print(f'替換後「{k}」改變了，已放棄寫入')
            return 1
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write(out)
    print(f'OK {os.path.basename(md)}：解題思路 {len(b["ideas_raw"])} 行')
    return 0


if __name__ == '__main__':
    sys.exit(main())
