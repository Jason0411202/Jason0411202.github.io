"""1731 Word Combinations：dp[i] 是拼出後綴 s[i..n-1] 的方法數，由後往前計算；沿 Trie 往下走一次，找出所有能放在開頭的單字。"""
from viz import C, Scene

TEXT = 'ababc'
WORDS = ['ab', 'abab', 'c', 'cb']
OUT = 2


def _ways(s):
    """暴力列出 s 的所有拼法，每種拼法是單字的清單。"""
    if not s:
        return [[]]
    return [[w] + rest for w in WORDS if s.startswith(w) for rest in _ways(s[len(w):])]


def first():
    """第一個單字決定之後，剩下的是哪個後綴。"""
    s = Scene('ababc 的第一個單字是 ab 時，剩下從位置 2 開始的 abc；第一個單字是 abab 時，剩下從位置 4 開始的 c。兩段後綴各有 1 種拼法，合計 2 種')
    size, gap, x = 42, 4, 40
    s.arr(x, 20, list(TEXT), first=0, size=size, gap=gap, fs=18, name='s')
    y, terms = 104, []
    heads = sorted({w[0] for w in _ways(TEXT)}, key=len)
    assert heads == ['ab', 'abab']
    for w in heads:
        k, rest = len(w), TEXT[len(w):]
        ways = _ways(rest)
        assert len(ways) == 1
        terms.append((k, len(ways)))
        a = s.arr(x, y, list(TEXT), first=0, size=size, gap=gap, fs=18, index=False)
        a.style(0, k - 1, 'on')
        a.style(k, len(TEXT) - 1, 'teal')
        s.label(300, y + 10, f'先放 {w}，剩下 {rest}', fs=16, anchor='start', fw=600)
        s.label(300, y + 34, f'dp[{k}] = {len(ways)}：只有 {" + ".join(ways[0])} 一種拼法', fs=15, anchor='start', fill=C.T, fw=500)
        y += size + 24
    total = sum(v for _, v in terms)
    assert total == OUT == len(_ways(TEXT))
    s.line(300, y - 6, 556, y - 6, stroke=C.LINE2, sw=1.4)
    s.label(300, y + 14, 'dp[0] = ' + ' + '.join(f'dp[{k}]' for k, _ in terms) + f' = {total}', fs=16, anchor='start', fw=700, fill=C.G)
    return s


def run():
    """範例：i 由後往前，每個 i 從根往下走一次。"""
    n = len(TEXT)
    s = Scene('範例 ababc 由後往前計算 dp：dp[5] = 1、dp[4] = 1、dp[3] = 0、dp[2] = 1、dp[1] = 0、dp[0] = 2，兩種拼法是 ab + ab + c 與 abab + c')
    size, gap, x, y = 50, 8, 70, 74
    d = size + gap
    a = s.arr(x, y, list(TEXT), first=0, size=size, gap=gap, fs=20, name='s')
    s.mono(a.cx(n), y + size + 12, n, fs=13, fill=C.MUTED)
    s.label(a.cx(n), y + size / 2, '空字串', fs=13, fill=C.MUTED)
    p = s.arr(x, y + size + 28, [''] * (n + 1), first=0, size=size, gap=gap, h=40, fs=19, name='dp', index=False)
    vi = s.var(466, y - 2, 'i', '', w=48, namew=22).hide()
    suf = s.label(552, y + 15, '', fs=16, anchor='start', fill=C.INK3, fw=500)
    form = s.mono(480, p.y + 20, '', fs=17, anchor='start', fw=600, fill=C.O)
    t = s.trie(WORDS, 60, 286, dx=104, dy=92, across=True, r=23, fs=14)
    kid, end = t.kid, set(t.end)

    def stub(v, ch, dx, dy):
        """節點 v 沒有 ch 的子節點：一段斷掉的紅色虛線，尾端是叉。"""
        (px, py), k = t.pos[v], (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / k, dy / k
        g = s.g(0, 0)
        g.line(px + ux * 28, py + uy * 28, px + ux * 72, py + uy * 72, stroke=C.R, sw=2.2, dash='4 4')
        g.rect(px + ux * 49 - 8, py + uy * 49 - 9, 16, 18, fill=C.PAPER, stroke='none', sw=0, rx=4)
        g.mono(px + ux * 49, py + uy * 49, ch, fs=15, fill=C.R, fw=700)
        g.mark(px + ux * 80, py + uy * 80, False, r=9)
        return g.hide()

    stubs = {(0, 'b'): stub(0, 'b', 1, 0), (2, 'c'): stub(2, 'c', 1, 0.8), (4, 'c'): stub(4, 'c', 1, 0)}
    dp = [0] * (n + 1)
    dp[n] = 1
    p[n].text(1).style('ok')
    s.step('上排是字串 s，下排的 `dp[i]` 是從位置 i 開始的後綴有幾種拼法，`dp[5]` 對應空字串，是 1。下方是字典的 Trie，青色外圈是單字的結尾。')

    arrows, bars = [], []

    def walk(path, hot):
        """path 是走過的節點（含根），hot 是目前的節點。"""
        for v in t:
            t[v].style('on' if v == hot else 'soft' if v in path else 'plain')
        for v in range(1, len(t)):
            t.edge(v).style('on' if v in path else 'idle')

    def rest():
        """新加入的橙色改回一般顏色。"""
        for e in arrows:
            e.set(stroke=C.OM)
        form.set(fill=C.INK3)

    say = {
        (4, 4): 'i = 4，後綴是 c。從根沿 c 走到節點 c，有青色外圈，所以 c 是單字。放完之後剩下空字串，把 `dp[5]` 加進 `dp[4]`。',
        (3, 3): 'i = 3，後綴是 bc。根沒有 b 的子節點，代表沒有單字以 b 開頭，立即停止，`dp[3]` = 0。',
        (2, 3): 'i = 2，後綴是 abc。從根沿 a、b 走到節點 ab，ab 是單字。放完之後剩下 c，把 `dp[4]` 加進 `dp[2]`。',
        (2, 4): '繼續讀 s[4] = c，節點 ab 沒有 c 的子節點，代表沒有單字以 abc 開頭，停止。`dp[2]` 確定是 1。',
        (1, 1): 'i = 1，後綴是 babc。根沒有 b 的子節點，立即停止，`dp[1]` = 0。',
        (0, 1): 'i = 0，後綴是整個 ababc。從根沿 a、b 走到節點 ab。放完 ab 之後剩下 abc，把 `dp[2]` 加進 `dp[0]`。',
        (0, 3): '不必回到根，從節點 ab 繼續沿 a、b 走到節點 abab，也是單字。放完之後剩下 c，把 `dp[4]` 加進 `dp[0]`。',
        (0, 4): '再讀 s[4] = c，節點 abab 沒有 c 的子節點，停止。`dp[0]` 確定是 2。',
    }
    said = set()
    vi.show()
    for i in range(n - 1, -1, -1):
        for e in arrows + bars + list(stubs.values()):
            e.hide()
        arrows, bars = [], []
        for k in range(n):
            a[k].style('dim' if k < i else 'plain')
        for k in range(n + 1):
            p[k].style('ok' if k > i else 'idle')
        p[i].text(0).style('soft')
        vi.set(i)
        suf.set(text=f'後綴 {TEXT[i:]}')
        form.set(text='')
        terms, v, path = [], 0, [0]
        walk(path, 0)
        s.phase(700)
        for j in range(i, n):
            ch = TEXT[j]
            if ch not in kid[v]:
                assert not any(w.startswith(TEXT[i:j + 1]) for w in WORDS)
                a[j].style('bad')
                stubs[v, ch].show()
                rest()
                p[i].style('ok')
                form.set(text=form.text or f'dp[{i}] = 0')
                s.step(say[i, j])
                said.add((i, j))
                break
            v = kid[v][ch]
            path.append(v)
            for k in range(i, j):
                a[k].style('soft')
            a[j].style('on')
            walk(path, v)
            if v not in end:
                rest()
                s.phase(520)
                continue
            s.phase(700)
            w = TEXT[i:j + 1]
            assert t.str[v] == w and w in WORDS
            bars.append(s.cell(a[i].x, y - 34 - 28 * len(bars), len(w) * d - gap, 24, w, 'teal', fs=15, rx=5))
            s.phase(700)
            dp[i] += dp[j + 1]
            terms.append(j + 1)
            p[j + 1].style('okfill')
            k = len(terms) - 1
            arrows.append(s.arrow(p.cx(j + 1) - 6, p.y + 46, p.cx(i) + 4 + 10 * k, p.y + 46, stroke=C.O, sw=2.4, bend=34 + 26 * k, head=8))
            p[i].text(dp[i]).style('warm')
            form.set(text=f'dp[{i}] = ' + ' + '.join(f'dp[{k}]' for k in terms) + f' = {dp[i]}', fill=C.O)
            s.step(say[i, j])
            said.add((i, j))
            p[j + 1].style('ok')
            p[i].style('soft')
    assert dp == [2, 0, 1, 0, 1, 1] and dp[0] == OUT and said == set(say)
    assert all(dp[i] == len(_ways(TEXT[i:])) for i in range(n + 1))
    ways = sorted(_ways(TEXT), key=len, reverse=True)
    assert ways == [['ab', 'ab', 'c'], ['abab', 'c']]
    for e in arrows + bars + list(stubs.values()):
        e.hide()
    walk([], None)
    for k in range(n):
        a[k].style('plain')
    for k in range(n + 1):
        p[k].style('ok' if k else 'okfill')
    for r, way in enumerate(ways):
        k = 0
        for w in way:
            s.cell(a[k].x, y - 34 - 28 * r, len(w) * d - gap, 24, w, 'ok', fs=15, rx=5)
            k += len(w)
        assert k == n
    vi.hide()
    suf.set(text='')
    form.set(text=f'dp[0] = {dp[0]}', fill=C.G)
    s.step('全部算完，`dp[0]` = 2，與範例輸出相同。上方兩列綠色長條就是這兩種拼法：ab + ab + c 與 abab + c。')
    return s
