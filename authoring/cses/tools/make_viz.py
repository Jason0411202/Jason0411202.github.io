"""執行 src/<章>/_viz/p<題號>.py，輸出該題的圖與動畫。

用法：python tools/make_viz.py <NN> [題號 ...] [--sheet <資料夾>] [--phases]
  每個檔案裡以底線以外字元開頭、沒有參數的函式各產生一張圖，檔名為 <題號>-<函式名稱，底線換成連字號>。
  有呼叫 step() 的是動畫 → _anim/<名稱>.json，其餘是靜態圖 → _svg/<名稱>.svg。
  --sheet 會另外把每一張圖（動畫則是每一步）排成一張 PNG，用來檢查實際的樣子。
  加上 --phases 時，檢查圖連同每一步的中間畫面一起列出，檔名是 <題號>-phases.png。
"""
import glob
import html
import importlib.util
import inspect
import json
import os
import pathlib
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import viz  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')
WORK = os.path.dirname(HERE)
CSS = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'lessons').replace(os.sep, '/').lstrip('/')


def load(path):
    spec = importlib.util.spec_from_file_location('viz_' + os.path.basename(path)[:-3], path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return [(n, f) for n, f in vars(m).items()
            if inspect.isfunction(f) and f.__module__ == m.__name__ and not n.startswith('_')
            and not inspect.signature(f).parameters]


def cap_html(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]*)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    return re.sub(r'(?<=\S)\^(\([^()]*\)|\w+)', lambda m: '<sup>' + m.group(1).strip('()') + '</sup>', s)


def sheet(path, figs):
    """figs 是 (名稱, [(svg, 說明)]) 的清單。"""
    from playwright.sync_api import sync_playwright
    from browser import launch
    body = ''
    for name, frames in figs:
        wide = len(frames) == 1
        body += f'<h2>{name}</h2><div class="{"one" if wide else "many"}">'
        for i, (svg, cap) in enumerate(frames, 1):
            body += f'<figure>{svg}<figcaption>{"" if wide else f"<i>{i}</i> "}{cap_html(cap)}</figcaption></figure>'
        body += '</div>'
    page_html = f'''<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="file:///{CSS}/_shared.css">
<link rel="stylesheet" href="file:///{CSS}/cses/cses.css">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>body{{padding:10px 14px;width:1480px;--mono:'JetBrains Mono','Noto Sans TC',monospace}}h2{{font:600 15px var(--mono);margin:12px 0 6px}}
.many{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}.one figure{{width:760px}}
figure{{background:var(--white);border:1px solid var(--border);border-radius:8px;padding:8px}}
svg{{width:100%;height:auto;display:block}}svg,code{{font-variant-ligatures:none}}figcaption{{font-size:13px;line-height:1.6;margin-top:6px;border-top:1px solid var(--border);padding-top:4px}}
figcaption i{{font:700 12px var(--mono);color:var(--ecc)}}figcaption code{{font-family:var(--mono);background:var(--paper3);padding:0 4px;border-radius:3px}}</style>{body}'''
    tmp = path[:-4] + '.html'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(page_html)
    with sync_playwright() as p:
        b = launch(p)
        pg = b.new_page(viewport={'width': 1510, 'height': 800})
        pg.goto(pathlib.Path(tmp).resolve().as_uri(), wait_until='load')
        pg.evaluate('document.fonts.ready.then(() => 1)')
        pg.screenshot(path=path, full_page=True)
        b.close()
    os.remove(tmp)
    print('  檢查圖', path)


def all_phases(s):
    """每一步的中間畫面與最後畫面，說明只寫在每一步的最後一格。"""
    s.frames()
    out, step, k = [], 0, 1
    for i, st in enumerate(s.snaps):
        end = i == s.ends[step]
        out.append((s._svg(st, {}), f'第 {step + 1} 步：{s.caps[step]}' if end else f'第 {step + 1} 步的中間畫面 {k}'))
        step, k = (step + 1, 1) if end else (step, k + 1)
    return out


def main():
    argv = sys.argv[1:]
    out = None
    phases = '--phases' in argv
    if phases:
        argv.remove('--phases')
    if '--sheet' in argv:
        i = argv.index('--sheet')
        out = argv[i + 1]
        del argv[i:i + 2]
        os.makedirs(out, exist_ok=True)
    nn, want = argv[0], set(argv[1:])
    src = glob.glob(os.path.join(WORK, 'src', nn + '_*'))[0]
    os.makedirs(os.path.join(src, '_anim'), exist_ok=True)
    for path in sorted(glob.glob(os.path.join(src, '_viz', 'p*.py'))):
        pid = os.path.basename(path)[1:-3]
        if want and pid not in want:
            continue
        figs = []
        for fn, f in load(path):
            name = f'{pid}-{fn.replace("_", "-")}'
            s = f()
            anim, stat = os.path.join(src, '_anim', name + '.json'), os.path.join(src, '_svg', name + '.svg')
            if s.animated:
                text, target, other = json.dumps(s.data(), ensure_ascii=False, separators=(',', ':')), anim, stat
                figs.append((name, all_phases(s) if phases else list(zip(s.frames(), s.caps))))
            else:
                text, target, other = s.static(), stat, anim
                figs.append((name, [(s.static(), '')]))
            with open(target, 'w', encoding='utf-8', newline='\n') as f2:
                f2.write(text)
            if os.path.exists(other):
                os.remove(other)
            print(f'{name}：{"動畫 " + str(len(s.caps)) + " 步" if s.animated else "圖"}，{len(text.encode("utf-8")) / 1024:.1f} KB')
        if out and figs:
            sheet(os.path.join(out, pid + ('-phases' if phases else '') + '.png'), figs)


if __name__ == '__main__':
    main()
