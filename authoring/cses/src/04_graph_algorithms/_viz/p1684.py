from itertools import product

from viz import *

M = 5
WISHES = [('+1', '+2'), ('-1', '+3'), ('+4', '-2')]
SAMPLE = '-+++-'
BAD = [('+1', '+2'), ('+1', '-2'), ('-1', '+2'), ('-1', '-2')]      # 自訂的無解例子
R = 22


def _no(p):
    """相反的條件。"""
    return ('-' if p[0] == '+' else '+') + p[1:]


def _edges(wishes):
    """每個願望加入的兩條推論，順序與 AC 程式相同。"""
    return [e for a, b in wishes for e in ((_no(a), b), (_no(b), a))]


def _scc(m, wishes):
    """與 AC 程式相同：Kosaraju 演算法，回傳每個條件的 SCC 編號。"""
    points = [f'{c}{x}' for x in range(1, m + 1) for c in '+-']      # 點 2x 是有放，點 2x + 1 是沒放
    g, rg = {p: [] for p in points}, {p: [] for p in points}
    for a, b in _edges(wishes):
        g[a].append(b)
        rg[b].append(a)
    vis, order, comp = set(), [], {}

    def dfs1(u):
        vis.add(u)
        for v in g[u]:
            if v not in vis:
                dfs1(v)
        order.append(u)

    def dfs2(u, c):
        comp[u] = c
        for v in rg[u]:
            if v not in comp:
                dfs2(v, c)

    for u in points:
        if u not in vis:
            dfs1(u)
    k = 0
    for u in order[::-1]:
        if u not in comp:
            k += 1
            dfs2(u, k)
    return comp


def _ok(wishes, answer):
    """每位成員有哪些願望成立。answer 的第 x 個字元是配料 x 的符號。"""
    return [[p for p in w if answer[int(p[1:]) - 1] == p[0]] for w in wishes]


COMP = _scc(M, WISHES)
ANSWER = ''.join('+' if COMP[f'+{x}'] > COMP[f'-{x}'] else '-' for x in range(1, M + 1))
assert ANSWER == '+++++' and sorted(COMP.values()) == list(range(1, 2 * M + 1))
assert COMP == {'-5': 1, '+5': 2, '-4': 3, '-3': 4, '-2': 5, '-1': 6, '+2': 7, '+4': 8, '+1': 9, '+3': 10}
assert all(COMP[a] < COMP[b] for a, b in _edges(WISHES))
assert all(_ok(WISHES, ANSWER)) and all(_ok(WISHES, SAMPLE))
assert len(set(_scc(2, BAD).values())) == 1 and not any(all(_ok(BAD, ''.join(t))) for t in product('+-', repeat=2))


def _point(s, x, y, p, style='plain', r=R):
    return s.cell(x - r, y - r, 2 * r, 2 * r, p, style, 18, r)


def imply():
    """每個願望改寫成兩條推論。"""
    s = Scene('範例三位成員的願望各自改寫成兩條推論：成員 1 得到 -1 推出 +2、-2 推出 +1，成員 2 得到 +1 推出 +3、-3 推出 -1，成員 3 得到 -4 推出 -2、+2 推出 +4')
    c1, c2 = 332, 552
    s.label(126, 16, '願望', fs=16, fill=C.MUTED, fw=600)
    s.label(c1, 16, '第一個不成立，第二個就要成立', fs=14, fill=C.MUTED, fw=600)
    s.label(c2, 16, '第二個不成立，第一個就要成立', fs=14, fill=C.MUTED, fw=600)
    for k, (a, b) in enumerate(WISHES):
        y = 64 + k * 64
        if k:
            s.line(4, y - 32, 660, y - 32, stroke=C.LINE, sw=1.2)
        s.label(4, y, f'成員 {k + 1}', fs=16, anchor='start', fw=600)
        s.cell(68, y - 18, 46, 36, a, 'soft', 18)
        s.label(130, y, '或', fs=15)
        s.cell(146, y - 18, 46, 36, b, 'teal', 18)
        for x, (p, q), style in zip((c1, c2), _edges([(a, b)]), ('teal', 'soft')):
            _point(s, x - 58, y, p)
            s.arrow(x - 34, y, x + 32, y, stroke=C.INK3, sw=2.2, head=10)
            _point(s, x + 58, y, q, style)
    return s


def loop():
    """有放與沒放可以互相推出，所以無解。"""
    s = Scene('自訂的無解例子：四位成員的願望推出 -1 到 +2 到 +1，再由 +1 到 -2 回到 -1，不放配料 1 就必須放，放了又不能放')
    for k, (a, b) in enumerate(BAD):
        y = 34 + k * 46
        s.label(4, y, f'成員 {k + 1}', fs=16, anchor='start', fw=600)
        s.cell(68, y - 17, 46, 34, a, 'plain', 18)
        s.cell(122, y - 17, 46, 34, b, 'plain', 18)
    pos = {'-1': (278, 103), '+2': (420, 26), '+1': (562, 103), '-2': (420, 180)}
    ring = [('-1', '+2', 0), ('+2', '+1', 1), ('+1', '-2', 3), ('-2', '-1', 2)]
    assert all((a, b) in _edges([BAD[k]]) for a, b, k in ring)
    g = s.graph(pos, [(a, b) for a, b, _ in ring], directed=True, r=R, fs=18, edge='ink')
    for a, b, k in ring:
        up = k < 2
        e = g.edge(a, b).style('on' if up else 'warm')
        x, y = e.at(0.5)
        s.label(x + (-34 if x < 420 else 34), y + (-14 if up else 16), f'成員 {k + 1}', fs=14, fill=C.V if up else C.O)
    g['-1'].style('bad')
    g['+1'].style('bad')
    s.label(420, 88, '不放 1，就必須放 1', fs=16, fill=C.V, fw=600)
    s.label(420, 118, '放 1，就不能放 1', fs=16, fill=C.O, fw=600)
    return s


def stairs():
    """假設某位成員的兩個願望都不成立，編號會比自己大。"""
    a, b = WISHES[1]
    chain = [a, _no(a), b, _no(b), a]
    assert chain == ['-1', '+1', '+3', '-3', '-1'] and {(chain[1], chain[2]), (chain[3], chain[4])} == set(_edges([(a, b)]))
    s = Scene('假設成員 2 的兩個願望 -1 與 +3 都不成立：-1 的編號小於 +1，+1 不大於 +3，+3 小於 -3，-3 又不大於 -1，繞一圈之後 -1 的編號比自己大，產生矛盾')
    w, gap, base = 58, 86, 236
    H = [44, 92, 104, 152, 164]
    X = [20 + k * (w + gap) for k in range(5)]
    style = ['bad', 'ok', 'black', 'ok', 'bad']
    for k, (p, h) in enumerate(zip(chain, H)):
        s.cell(X[k], base - h, w, h, '', style[k], rx=5)
        s.mono(X[k] + w / 2, base + 20, p, fs=20, fw=700, fill={'bad': C.R, 'ok': C.G, 'black': C.INK3}[style[k]])
        if k in (1, 3):
            s.label(X[k] + w / 2, base - 18, '選到', fs=15, fill=C.G, fw=600)
    why = ['選到 +1', '+1 → +3', '選到 -3', '-3 → -1']
    for k, text in enumerate(why):
        x = X[k] + w + gap / 2
        top = base - H[k + 1]
        s.arrow(X[k] + w + 8, base - H[k] + 8, X[k + 1] - 8, top + 8, stroke=C.V if k % 2 else C.G, sw=2.4, head=9)
        s.label(x, base + 20, '變大' if k % 2 == 0 else '不變或變大', fs=14, fill=C.MUTED)
        s.mono(x, base - 14, text, fs=14, fw=600, fill=C.V if k % 2 else C.G) if k % 2 else s.label(x, base - 14, text, fs=14, fw=600, fill=C.G)
        s.label(x, base - 36, '①②③④'[k], fs=16, fill=C.V if k % 2 else C.G, fw=700)
    s.line(X[0] + w / 2, base - H[0] - 6, X[0] + w / 2, 40, stroke=C.R, sw=1.8, dash='5 5')
    s.line(X[4] + w / 2, base - H[4] - 6, X[4] + w / 2, 40, stroke=C.R, sw=1.8, dash='5 5')
    s.line(X[0] + w / 2, 40, X[4] + w / 2, 40, stroke=C.R, sw=1.8, dash='5 5')
    s.label((X[0] + X[4] + w) / 2, 22, '同一個 -1，編號卻不同，矛盾', fs=17, fill=C.R, fw=700)
    return s


def run():
    """範例推演：建立蘊含圖、求 SCC 編號、選出編號較大的條件。"""
    s = Scene('範例的蘊含圖：三位成員加入六條邊，形成 -3、-1、+2、+4 與 -4、-2、+1、+3 兩條鏈，配料 5 沒有邊。每種配料的有放編號都比較大，程式選出 + + + + +，三位成員都至少有一個願望成立')
    top, low = ['-3', '-1', '+2', '+4', '-5'], ['-4', '-2', '+1', '+3', '+5']
    X = [44, 154, 264, 374, 500]
    pos = {**{p: (x, 62) for p, x in zip(top, X)}, **{p: (x, 152) for p, x in zip(low, X)}}
    edges = _edges(WISHES)
    g = s.graph(pos, edges, directed=True, r=R, fs=18, edge='ink')
    tag = {p: g.tag(p, '', 'up' if p in top else 'down', fs=16, color=C.V, d=15 if p in top else 17) for p in pos}
    for e in edges:
        g.edge(*e).hide()
    wish, marks = [], []
    for k, w in enumerate(WISHES):
        x = 20 + k * 182
        s.label(x, 236, f'成員 {k + 1}', fs=15, anchor='start', fw=600)
        wish.append({p: s.cell(x + 54 + i * 46, 219, 40, 34, p, 'plain', 17) for i, p in enumerate(w)})
        marks.append(s.mark(x + 156, 236, True, r=10).hide())
    s.label(96, 282, '配料', fs=15, fill=C.MUTED, anchor='end')
    for k in range(M):
        s.mono(130 + k * 52, 282, k + 1, fs=15, fill=C.MUTED)
    rows = {}
    for name, y, _ in (('程式輸出', 304, ANSWER), ('範例輸出', 356, SAMPLE)):
        rows[name] = (s.label(96, y + 19, name, fs=15, anchor='end', fw=600), [s.cell(108 + k * 52, y, 44, 38, '', 'ghost', 20) for k in range(M)])
    rows['範例輸出'][0].hide()
    for c in rows['範例輸出'][1]:
        c.hide()
    out = rows['程式輸出'][1]
    comp = s.mono(396, 323, '', fs=18, fw=700, fill=C.V, anchor='start')

    def check(answer):
        for w, good, m in zip(wish, _ok(WISHES, answer), marks):
            assert good
            for p, c in w.items():
                c.style('ok' if p in good else 'dim')
            m.show()

    def add(k):
        for e in edges:
            g.edge(*e).style('ink')
        for w in wish:
            for c in w.values():
                c.style('plain')
        for c in wish[k].values():
            c.style('soft')
        for a, b in _edges([WISHES[k]]):
            s.phase(700)
            g.edge(a, b).show().style('on')

    def pick(x):
        """比較配料 x 兩個條件的編號，選較大的。"""
        a, b = f'+{x}', f'-{x}'
        win, lose = (a, b) if COMP[a] > COMP[b] else (b, a)
        g[a].style('on')
        g[b].style('on')
        comp.set(text=f'#{COMP[win]} > #{COMP[lose]}')
        s.phase(1000)
        g[win].style('okfill')
        g[lose].style('dim')
        out[x - 1].text(win[0]).style('okfill')

    s.step('每個圓圈是一個條件：`+1` 是放配料 1，`-1` 是不放配料 1，其他配料也一樣。中間是三位成員的願望，每位成員至少要有一個成立。')
    add(0)
    s.step('先把願望變成邊。成員 1 的願望是 `+1` 或 `+2`：`-1` 成立時 `+2` 就要成立，`-2` 成立時 `+1` 就要成立，所以加入上下兩條紫色的邊。')
    add(1)
    s.step('成員 2 的願望是 `-1` 或 `+3`，用同樣的方式加入 `+1 → +3` 與 `-3 → -1`。')
    add(2)
    s.step('成員 3 的願望是 `+4` 或 `-2`，加入 `-4 → -2` 與 `+2 → +4`。沒有成員提到配料 5，所以 `+5` 與 `-5` 都沒有邊。')
    for e in edges:
        g.edge(*e).style('ink')
    for w in wish:
        for c in w.values():
            c.style('plain')
    for p in pos:
        g[p].style('soft')
    s.step('所有邊都往右指，沒有環，任何兩個條件都不能互相抵達，所以 10 個條件各自是一個 SCC。每種配料的兩個條件都在不同的 SCC，一定有解。')
    for p in pos:
        g[p].style('plain')
        tag[p].set(text=f'#{COMP[p]}')
    s.step('紫色的數字是 Kosaraju 演算法給每個 SCC 的編號。每條邊都從編號小的指向編號大的，例如上排由左到右是 4、6、7、8。')
    pick(1)
    s.step('每種配料選編號較大的條件。配料 1 的 `+1` 是 9、`-1` 是 6，所以選 `+1`，標成綠色，沒選到的 `-1` 變淡。')
    for x in (2, 3, 4):
        pick(x)
        s.phase(800) if x < 4 else None
    s.step('配料 2、3、4 用同樣的方式比較：7 > 5、10 > 4、8 > 3，都選到有放。')
    pick(5)
    s.step('配料 5 沒有出現在願望中，選哪一個都可以。程式同樣選編號較大的 `+5`。')
    comp.set(text='')
    frame = s.rect(102, 298, 264, 50, fill='none', stroke=C.V, sw=2.4, rx=10, op=1)
    check(ANSWER)
    s.step('用紫框裡的程式輸出核對三位成員，綠色是成立的願望。每位成員都至少有一個，所以 `+ + + + +` 是合法答案。')
    rows['範例輸出'][0].show()
    for c, t in zip(rows['範例輸出'][1], SAMPLE):
        c.show()
        c.text(t).style('ok')
    s.phase(700)
    frame.set(y=350)
    for x, t in enumerate(SAMPLE, 1):
        g[f'{t}{x}'].style('ok')
        g[_no(f'{t}{x}')].style('dim')
    check(SAMPLE)
    s.step('範例的答案是 `- + + + -`，與程式不同，淺綠色是它選到的條件。每位成員同樣至少有一個願望成立，兩種答案都合法，輸出任意一種即可。')
    return s
