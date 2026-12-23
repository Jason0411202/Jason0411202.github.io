"""1733 Finding Periods：把字串複製一份往右移 p 格，重疊的部分全部相同，長度 p 的前綴就是週期。"""
from viz import C, Scene

TEXT = 'abcabca'
OUT = [3, 6, 7]


def _z(s):
    """AC 程式的 Z 演算法。"""
    n, z = len(s), [0] * len(s)
    left = right = 0
    for i in range(1, n):
        if i < right:
            z[i] = min(z[i - left], right - i)
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1
        if i + z[i] > right:
            left, right = i, i + z[i]
    return z


def _periods(s):
    """依定義檢查：前 p 個字元重複接起來，取前 n 個字元是否等於 s。"""
    n = len(s)
    return [p for p in range(1, n + 1) if (s[:p] * n)[:n] == s]


class _Shift:
    """上排是 s，下排是可以往右移的複製，超出 s 結尾的格子變成灰色。"""

    def __init__(self, s, text, x, y, size=40, gap=4, down=112, index=True):
        self.text, self.n, self.x, self.d = text, len(text), x, size + gap
        self.top = s.arr(x, y, list(text), first=0, size=size, gap=gap, fs=18, name='s', index=index)
        self.g = s.g(x, y + down)
        self.low = self.g.arr(0, 0, list(text), first=0, size=size, gap=gap, fs=18, index=False)

    def col(self, i):
        """第 i 行格子的左緣。"""
        return self.x + i * self.d

    def move(self, p):
        self.g.move(self.x + p * self.d)
        for i in range(self.n):
            self.top[i].style('plain')
            self.low[i].style('dim' if i + p >= self.n else 'plain')

    def mark(self, p, k, name='ok'):
        """重疊部分左端起第 k 格上下兩個字元換成同一種樣式。"""
        self.top[p + k].style(name)
        self.low[k].style(name)


def tile():
    """p = 3：切成 abc、abc、a 三段，與往右移 3 格的自己對齊。"""
    n, p = len(TEXT), 3
    s = Scene('abcabca 每 3 格切成一段，與往右移 3 格的自己對齊。上排的第 2 段對到下排的第 1 段，上排的第 3 段對到下排的第 2 段的開頭，重疊的 4 格全部相同')
    m = _Shift(s, TEXT, 40, 56)
    m.move(p)
    for k in range(n - p):
        assert TEXT[k] == TEXT[k + p]
        m.mark(p, k)
    for k in range((n + p - 1) // p):
        a, b = k * p, min((k + 1) * p, n) - 1
        m.top.brace(a, b, f'第 {k + 1} 段', down=False, color=C.V, fs=14)
        if a + p < n:
            s.brace(m.col(a + p), m.col(a + p + p) - 4, 56 + 112 + 45, f'第 {k + 1} 段', color=C.V, fs=14)
            s.line(m.col(a + p) - 2, 40, m.col(a + p) - 2, 218, stroke=C.VM, sw=1.6, dash='5 5')
    s.arrow(m.col(0), 56 + 112 + 34, m.col(p) - 14, 56 + 112 + 34, stroke=C.O, sw=2)
    s.label((m.col(0) + m.col(p) - 14) / 2, 56 + 112 + 14, f'往右移 {p} 格', fs=15, fill=C.O, fw=600)
    return s


def partial():
    """自訂例子：開頭相同但中途出現不同的字元。"""
    text, p = 'ababac', 2
    n, z = len(text), _z(text)
    s = Scene('自訂例子 ababac 往右移 2 格，重疊 4 格，前 3 格相同，最後一格是 c 與 b，所以 z[2] = 3 小於 4，2 不是週期')
    m = _Shift(s, text, 40, 50, down=70)
    m.move(p)
    for k in range(z[p]):
        m.mark(p, k)
    m.mark(p, z[p], 'bad')
    assert z[p] == 3 and n - p == 4 and p not in _periods(text)
    m.top.brace(p, n - 1, f'重疊 {n - p} 格', down=False, color=C.INK3, fs=14)
    s.label(420, 62, f'綠色只有 {z[p]} 格，z[{p}] = {z[p]}', fs=15, anchor='start', fw=600, fill=C.G)
    s.label(420, 88, '第 4 格是 c 與 b，不相同', fs=15, anchor='start', fill=C.R, fw=500)
    s.label(420, 114, f'ab 重複接起來是 {(text[:p] * n)[:n]}，不是 {text}', fs=14, anchor='start', fill=C.INK3)
    return s


def run():
    """範例：p 由 1 到 7。"""
    n, z = len(TEXT), _z(TEXT)
    s = Scene('範例 abcabca 往右移 p 格：p = 3 時重疊的 4 格全部相同，p = 6 時重疊的 1 格相同，p = 7 時沒有重疊，其餘的 p 第一格就不同，所以週期是 3、6、7')
    x, y = 60, 56
    m = _Shift(s, TEXT, x, y, down=78)
    # 重疊部分的括號，寬度隨 p 改變
    def span(p):
        a, b = m.col(p), m.col(n) - 4
        return f'M{a} {y - 8} v-8 H{b} v8', (a + b) / 2

    br = s.g(0, 0)
    d, mid = span(1)
    line = br.path(d, stroke=C.INK3, sw=1.6, join='round')
    name = br.label(mid, y - 30, '', fs=14, fill=C.INK3, fw=600)
    br.hide()
    yv = y + 78 + 76
    vp = s.var(x, yv, 'p', '', w=44, namew=22)
    vz = s.var(x + 106, yv, 'z[p]', '', w=44, namew=48)
    vn = s.var(x + 236, yv, 'n - p', '', w=44, namew=58)
    note = s.label(x + 366, yv + 17, '', fs=16, anchor='start', fw=600)
    tray = s.tray(x + 58, yv + 52, 3, w=44, h=34)
    s.label(x + 48, yv + 76, '週期', fs=14, fill=C.MUTED, anchor='end')
    for v in (vp, vz, vn):
        v.set(style='idle')
    s.step('上排是 s，下排是同一個 s，接著把下排往右移 p 格。從重疊部分的左端往右比較，連續相同的格數是 `z[p]`，等於重疊的格數 n - p 時，p 就是週期。')
    text = {
        1: 'p = 1：重疊 6 格，左端第一格是 b 與 a，不同，`z[1]` = 0，不等於 6，1 不是週期。',
        2: 'p = 2：重疊 5 格，左端第一格是 c 與 a，不同，`z[2]` = 0，不等於 5，2 不是週期。',
        3: 'p = 3：重疊 4 格，abca 與 abca 全部相同，`z[3]` = 4，等於 7 - 3，3 是週期。',
        4: 'p = 4：重疊 3 格，左端第一格是 b 與 a，不同，`z[4]` = 0，不等於 3，4 不是週期。',
        5: 'p = 5：重疊 2 格，左端第一格是 c 與 a，不同，`z[5]` = 0，不等於 2，5 不是週期。',
        6: 'p = 6：重疊 1 格，a 與 a 相同，`z[6]` = 1，等於 7 - 6，6 是週期。',
    }
    out = []

    def push(p):
        c = s.cell(m.col(n) + 20, yv + 59, 44, 34, p, 'ok', fs=18).hide()
        s.phase(30)
        c.show()
        c.move(*tray.slot(len(out)))
        out.append((p, c))

    for p in range(1, n):
        m.move(p)
        d, mid = span(p)
        line.set(d=d)
        name.set(text=f'重疊 {n - p} 格', x=mid)
        br.show()
        vp.set(p, 'soft')
        vz.set('', 'soft')
        vn.set(n - p, 'soft')
        note.set(text='')
        s.phase(700)
        for k in range(z[p]):
            m.mark(p, k)
            s.phase(320)
        if p + z[p] < n:
            assert TEXT[z[p]] != TEXT[p + z[p]]
            m.mark(p, z[p], 'bad')
        ok = z[p] == n - p
        vz.set(z[p], 'ok' if ok else 'bad')
        vn.set(style='ok' if ok else 'bad')
        note.set(text=f'相等，{p} 是週期' if ok else '不相等', fill=C.G if ok else C.R)
        if ok:
            push(p)
        s.step(text[p])
    br.hide()
    m.move(n)
    vp.set(n)
    vz.set('', 'idle')
    vn.set(0, 'idle')
    note.set(text=f'{n} 一定是週期', fill=C.G)
    push(n)
    for _, c in out:
        c.style('okfill')
    assert [p for p, _ in out] == OUT == _periods(TEXT)
    s.step('p = 7：兩排完全錯開，沒有字元需要比較，整個字串一定是週期。`z` 只到 `z[6]`，沒有 `z[7]`，所以程式在最後固定輸出 7。答案是 3 6 7。')
    return s
