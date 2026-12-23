"""檢查動畫是否改到一開始不存在的屬性（播放器會因此出錯）。用法：python chk_missing.py <_anim 資料夾…>"""
import glob, json, os, re, sys
from xml.etree import ElementTree as ET
bad = n = 0
for d in sys.argv[1:]:
    for f in sorted(glob.glob(os.path.join(d, '*.json'))):
        n += 1
        j = json.load(open(f, encoding='utf-8'))
        svg = j['svg'] if j['svg'].lstrip().startswith('<svg') else '<svg>' + j['svg'] + '</svg>'
        root = ET.fromstring(svg.replace('xmlns=', 'data-ns='))
        els = {e.get('data-k'): e for e in root.iter() if e.get('data-k')}
        seen = set()
        for i, phases in enumerate(j['steps']):
            for ph in (phases if isinstance(phases, list) else [phases]):
                for k, attrs in ph.items():
                    if k == '~': continue
                    e = els.get(k)
                    if e is None: print(f, '第', i + 1, '步：找不到元素', k); bad += 1; continue
                    for a in attrs:
                        if a not in ('#', '~') and e.get(a) is None and (k, a) not in seen:
                            seen.add((k, a)); bad += 1
                            print(os.path.basename(f), f'第 {i+1} 步：元素 {k} <{e.tag}> 一開始沒有 {a}，改成 {attrs[a]}')
print('==', n, '個動畫，', bad, '個問題')
