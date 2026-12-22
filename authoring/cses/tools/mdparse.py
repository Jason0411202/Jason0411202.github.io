"""共用的 md 原始檔解析器（Windows Python 與 WSL python3 皆可用）。

一題一檔，格式見 SPEC.md 第 2 節。parse_problem() 回傳 dict：
  name, tags, statement(list[str] 原始行), ranges(list[str]),
  samples(list[(input_text, output_text)]), ideas(list[str]), ideas_raw(list[str]), code(str)
解析失敗時丟出 ParseError，訊息會指出哪一段有問題。
"""
import re


class ParseError(Exception):
    pass


SECTIONS = ['技術', '題目敘述', '範例測資', '解題思路', 'AC 程式']


def read_text(path):
    with open(path, 'rb') as f:
        raw = f.read()
    if raw.startswith(b'\xef\xbb\xbf'):
        raw = raw[3:]
    text = raw.decode('utf-8')
    return text.replace('\r\n', '\n').replace('\r', '\n')


def _strip_blank(lines):
    while lines and lines[0].strip() == '':
        lines = lines[1:]
    while lines and lines[-1].strip() == '':
        lines = lines[:-1]
    return lines


def _strip_fence(lines):
    lines = _strip_blank(list(lines))
    if lines and lines[0].startswith('```') and lines[-1].strip() == '```' and len(lines) >= 2:
        lines = lines[1:-1]
    return lines


def parse_problem(text):
    lines = text.split('\n')
    if not lines or not lines[0].startswith('## '):
        raise ParseError('第一行必須是「## <CSES 英文題名>」')
    name = lines[0][3:].strip()
    # 依 ### 標題切段（AC 程式段內的 ``` 區塊不會有 ### 開頭的行）
    secs, order, cur = {}, [], None
    in_code = False
    for ln in lines[1:]:
        if ln.startswith('```'):
            in_code = not in_code
        if not in_code and ln.startswith('### '):
            cur = ln[4:].strip()
            if cur in secs:
                raise ParseError(f'重複的段落「### {cur}」')
            secs[cur] = []
            order.append(cur)
            continue
        if cur is None:
            if ln.strip():
                raise ParseError('題名與「### 技術」之間不可有其他內容')
            continue
        secs[cur].append(ln)
    if order != SECTIONS:
        raise ParseError(f'段落順序必須是 {SECTIONS}，實際為 {order}')

    # 技術
    tags = []
    for ln in _strip_blank(secs['技術']):
        m = re.match(r'^\* (.+)$', ln)
        if not m:
            raise ParseError(f'「### 技術」只能放「* 標籤」行：{ln!r}')
        tags.append(m.group(1).strip())

    # 題目敘述 + 測資範圍
    st = secs['題目敘述']
    idx = [i for i, ln in enumerate(st) if ln.strip() == '測資範圍']
    if len(idx) != 1:
        raise ParseError('「### 題目敘述」中必須剛好有一行「測資範圍」')
    statement = _strip_blank(st[:idx[0]])
    ranges = []
    for ln in _strip_blank(st[idx[0] + 1:]):
        m = re.match(r'^\* (.+)$', ln)
        if not m:
            raise ParseError(f'「測資範圍」下只能放「* 範圍」行：{ln!r}')
        ranges.append(m.group(1).strip())
    if not statement:
        raise ParseError('題目敘述是空的')
    if not ranges:
        raise ParseError('測資範圍是空的')

    # 範例測資
    samples, mode, buf, cur_in = [], None, [], None
    for ln in secs['範例測資'] + ['Input:']:  # 哨兵
        if ln.strip() in ('Input:', 'Output:'):
            if mode == 'in':
                cur_in = '\n'.join(_strip_fence(buf))
            elif mode == 'out':
                samples.append((cur_in, '\n'.join(_strip_fence(buf))))
                cur_in = None
            elif mode is None and any(x.strip() for x in buf):
                raise ParseError('「### 範例測資」第一行必須是「Input:」')
            want = 'in' if ln.strip() == 'Input:' else 'out'
            if want == 'out' and mode != 'in':
                raise ParseError('「Output:」前面必須先有「Input:」')
            if want == 'in' and mode == 'in':
                raise ParseError('連續兩個「Input:」，中間缺少「Output:」')
            mode, buf = want, []
        else:
            buf.append(ln)
    if not samples:
        raise ParseError('沒有任何一組 Input/Output 範例')

    # 解題思路：v1 章節用 ideas（每個非空行一個重點），v2 章節用 ideas_raw（保留空行的原始行，見 ideas_md.py）
    ideas = [ln.rstrip() for ln in secs['解題思路'] if ln.strip()]
    if not ideas:
        raise ParseError('解題思路是空的')
    ideas_raw = [ln.rstrip() for ln in _strip_blank(secs['解題思路'])]

    # AC 程式
    body = _strip_blank(secs['AC 程式'])
    if not body or body[0].strip() != '```cpp' or body[-1].strip() != '```':
        raise ParseError('「### AC 程式」必須是一個 ```cpp ... ``` 區塊')
    code_lines = body[1:-1]
    if any(ln.startswith('```') for ln in code_lines):
        raise ParseError('「### AC 程式」只能有一個 code block')
    code = '\n'.join(code_lines) + '\n'

    return {'name': name, 'tags': tags, 'statement': statement, 'ranges': ranges,
            'samples': samples, 'ideas': ideas, 'ideas_raw': ideas_raw, 'code': code}


def parse_templates(text):
    """_templates.md：多個「## 模板名稱」，每個底下是說明行 + 一個 ```cpp 區塊。"""
    lines = text.split('\n')
    items, cur = [], None
    in_code = False
    for ln in lines:
        if ln.startswith('```'):
            in_code = not in_code
        if not in_code and ln.startswith('## '):
            cur = {'name': ln[3:].strip(), 'lines': []}
            items.append(cur)
            continue
        if cur is None:
            if ln.strip():
                raise ParseError('檔案開頭必須是「## 模板名稱」')
            continue
        cur['lines'].append(ln)
    out = []
    for it in items:
        body = it['lines']
        starts = [i for i, ln in enumerate(body) if ln.strip() == '```cpp']
        if len(starts) != 1:
            raise ParseError(f'模板「{it["name"]}」必須剛好有一個 ```cpp 區塊')
        s = starts[0]
        e = None
        for j in range(s + 1, len(body)):
            if body[j].strip() == '```':
                e = j
                break
        if e is None:
            raise ParseError(f'模板「{it["name"]}」的 code block 沒有結尾')
        desc = [ln.rstrip() for ln in body[:s] if ln.strip()]
        after = [ln for ln in body[e + 1:] if ln.strip()]
        if after:
            raise ParseError(f'模板「{it["name"]}」的 code block 後面不可再有內容')
        if not desc:
            raise ParseError(f'模板「{it["name"]}」缺少說明行')
        out.append({'name': it['name'], 'desc': desc, 'code': '\n'.join(body[s + 1:e]) + '\n'})
    if not out:
        raise ParseError('沒有任何模板')
    return out
