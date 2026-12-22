#!/usr/bin/env python3
"""把瀏覽器批次結果併入 status.json。

用法：python -I tools/update_status.py <batch>
  讀 submit/<batch>.json（cses_js.py 產生）與 submit/<batch>_result.json（瀏覽器結果 {batch, results}），
  併入 status.json：{題號: {verdict, sub, max_time, tests, lang, code_sha, md, history, fail?}}。
  印出一題一行的摘要（含最慢測資／時限）。
另：python -I tools/update_status.py --check
  檢查每個 md 的程式碼 sha 是否等於 status.json 記錄的 ACCEPTED 版本。
"""
import glob
import hashlib
import json
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, 'tools'))
from mdparse import parse_problem, read_text  # noqa: E402

SP = os.path.join(W, 'status.json')


def load_status():
    if os.path.exists(SP):
        return json.load(open(SP, encoding='utf-8'))
    return {}


def save_status(st):
    with open(SP, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(sorted(st.items(), key=lambda kv: int(kv[0]))), f, ensure_ascii=False, indent=1)


def limit_of(tid):
    lim = json.load(open(os.path.join(W, 'statements', 'limits.json'), encoding='utf-8'))
    t = lim.get(tid, {}).get('time', '')
    try:
        return float(t.split()[0])
    except (ValueError, IndexError):
        return None


def merge(batch):
    side = json.load(open(os.path.join(W, 'submit', f'{batch}.json'), encoding='utf-8'))
    res = json.load(open(os.path.join(W, 'submit', f'{batch}_result.json'), encoding='utf-8'))
    if isinstance(res, str):
        res = json.loads(res)
    st = load_status()
    for r in res['results']:
        tid = r.get('id') or ''
        if not tid:
            print('  （略過：結果沒有題號）', r)
            continue
        old = st.get(tid, {})
        hist = old.get('history', [])
        if r.get('sub') and r['sub'] not in hist:
            hist.append(r['sub'])
        rec = {
            'verdict': r.get('verdict') or r.get('status') or r.get('error', '?'),
            'sub': r.get('sub'),
            'max_time': r.get('max'),
            'tests': r.get('n'),
            'lang': r.get('lang', ''),
            'history': hist,
        }
        info = side['tasks'].get(tid)
        if info:
            rec['code_sha'] = info['sha']
            rec['md'] = info['md'].replace('/_orig/', '/')
        elif old.get('sub') == r.get('sub'):
            rec['code_sha'] = old.get('code_sha')
            rec['md'] = old.get('md')
        if r.get('reused'):
            rec['reused'] = True
        if r.get('fail'):
            rec['fail'] = r['fail']
        if r.get('report'):
            rec['report'] = r['report']
        st[tid] = rec
        lim = limit_of(tid)
        ratio = f'{r.get("max", 0) / lim:.0%}' if lim and r.get('max') is not None else '-'
        print(f'{tid}\t{rec["verdict"]}\tsub={rec["sub"]}\tmax={rec["max_time"]}s/{lim}s ({ratio})'
              f'\ttests={rec["tests"]}{"  reused" if r.get("reused") else ""}')
        if r.get('fail'):
            f = r['fail']
            print(f'    first fail: test #{f.get("test")} {f.get("verdict")} {f.get("time")}')
    save_status(st)


def check():
    st = load_status()
    bad = 0
    for md in sorted(glob.glob(os.path.join(W, 'src', '*', '*_*.md'))):
        if os.path.basename(md).startswith('_'):  # _templates.md 等章節檔不是題目
            continue
        tid = os.path.basename(md).rsplit('_', 1)[1][:-3]
        try:
            code = parse_problem(read_text(md))['code']
        except Exception as e:  # noqa: BLE001
            print(f'{tid}\tPARSE ERROR {e}')
            bad += 1
            continue
        sha = hashlib.sha256(code.encode('utf-8')).hexdigest()
        s = st.get(tid)
        if not s:
            print(f'{tid}\tNOT SUBMITTED')
            bad += 1
        elif s.get('verdict') != 'ACCEPTED':
            print(f'{tid}\t{s.get("verdict")}\tsub={s.get("sub")}')
            bad += 1
        elif s.get('code_sha') != sha:
            print(f'{tid}\tCODE CHANGED AFTER AC (md 與 AC 版本不同)')
            bad += 1
    print(f'{bad} problem(s) need attention')
    return bad


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:] == ['--check']:
        sys.exit(1 if check() else 0)
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    merge(sys.argv[1])


if __name__ == '__main__':
    main()
