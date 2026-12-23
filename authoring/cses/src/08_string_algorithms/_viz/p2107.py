"""2107 String Functions：同一個字串與自己對齊比較。z 從位置 i 往右數，pi 到位置 i 為止往左數。"""
from viz import C, Scene

TEXT = 'abaabca'
Z, PI = [0, 0, 1, 2, 0, 0, 1], [0, 0, 1, 1, 2, 0, 1]


def _z_run(s):
    """依 AC 程式執行，回傳每個 i 的 (i, l, r, 下界, z[i]) 與整個 z，其中 l、r 是處理 i 之前的值。"""
    n, z, l, r, out = len(s), [0] * len(s), 0, 0, []
    for i in range(1, n):
        low = min(r - i, z[i - l]) if i < r else 0
        z[i] = low
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1
        out.append((i, l, r, low, z[i]))
        if i + z[i] > r:
            l, r = i, i + z[i]
    return out, z


def _pi_run(s):
    """依 AC 程式執行，回傳每個 i 依序比較的 j 與整個 pi。"""
    n, pi, out = len(s), [0] * len(s), []
    for i in range(1, n):
        j, seen = pi[i - 1], []
        while j > 0 and s[i] != s[j]:
            seen.append(j)
            j = pi[j - 1]
        seen.append(j)
        out.append((i, seen))
        pi[i] = j + (s[i] == s[j])
    return out, pi


def _slow(s):
    """暴力法依題目定義計算兩個函數。"""
    n = len(s)
    z = [0] + [max(k for k in range(n - i + 1) if s[i:i + k] == s[:k]) for i in range(1, n)]
    pi = [max(k for k in range(i + 1) if s[i + 1 - k:i + 1] == s[:k]) for i in range(n)]
    return z, pi


class _Rows:
    """上排 s、中排是可以左右移動的同一個 s、下排是要計算的陣列。"""

    def __init__(self, s, text, x, y, name, size=42, gap=6):
        self.s, self.text, self.n = s, text, len(text)
        self.x, self.y, self.size, self.d = x, y, size, size + gap
        self.top = s.arr(x, y, list(text), first=0, size=size, gap=gap, fs=18, name='s')
        self.g = s.g(x + self.d, y + size + 36)
        self.low = self.g.arr(0, 0, list(text), first=0, size=size, gap=gap, fs=18, index=False)
        self.val = s.arr(x, y + 2 * size + 62, [''] * self.n, first=0, size=size, h=34, gap=gap, fs=17, name=name, index=False)
        self.val[0].text(0).style('soft')

    def align(self, c):
        """中排的開頭移到第 c 行，超出 s 結尾的格子不畫。"""
        self.c = c
        self.g.move(self.x + c * self.d)
        for k in range(self.n):
            self.top[k].style('plain')
            self.low[k].style('plain')
            self.low[k].show(1 if c + k < self.n else 0)

    def mark(self, k, name):
        """中排第 k 格與它正上方的格子換成同一種樣式。"""
        self.low[k].style(name)
        self.top[self.c + k].style(name)

    def put(self, i, v):
        self.val[i].text(v).style('warm')

    def rest(self, upto):
        """已經算好的前 upto + 1 格改回一般顏色。"""
        for k in range(upto + 1):
            self.val[k].style('soft')


def where():
    """同一段 ab，z 記在開頭的位置，pi 記在結尾的位置。"""
    n, (z, pi) = len(TEXT), _slow(TEXT)
    assert (z, pi) == (Z, PI) and TEXT[3:5] == TEXT[:2] and z[3] == pi[4] == 2
    s = Scene('範例 abaabca 的位置 3 到 4 是 ab，與開頭的 ab 相同。z[3] = 2 記在這一段的開頭，pi[4] = 2 記在這一段的結尾')
    size, gap, x, y = 44, 6, 66, 40
    a = s.arr(x, y, list(TEXT), first=0, size=size, gap=gap, fs=19, name='s')
    for l in (0, 3):
        a.style(l, l + 1, 'ok')
    a.brace(0, 1, '字串的開頭', down=False, color=C.G, fs=14)
    a.brace(3, 4, '與開頭相同', down=False, color=C.G, fs=14)
    left, right = a.cx(3) - size / 2, a.cx(4) + size / 2
    xt = x + n * (size + gap) + 14
    for name, vals, at, y1, p, q, style, color, text in (
            ('z', z, 3, a.low + 16, left, right, 'on', C.V, '從位置 3 開始，往右數 2 格'),
            ('pi', pi, 4, a.low + 98, right, left, 'tealfill', C.T, '到位置 4 為止，往左數 2 格')):
        s.arrow(p, y1, q, y1, stroke=color, sw=2.6, head=8)
        row = s.arr(x, y1 + 12, vals, first=0, size=size, h=36, gap=gap, fs=17, name=name, index=False)
        row[at].style(style)
        s.label(xt, y1 + 18, f'{name}[{at}] = {vals[at]}', fs=16, fill=color, anchor='start', fw=700)
        s.label(xt, y1 + 42, text, fs=15, fill=C.INK3, anchor='start')
    return s


def reuse():
    """自訂例子：i 落在 [l, r) 內時，沿用對應位置的 z。"""
    text = 'aabaacaabaab'
    n, (run, z) = len(text), _z_run(text)
    assert z == _slow(text)[0]
    step = {i: (l, r, low, v) for i, l, r, low, v in run}
    assert z[6] == 5 and step[7] == (6, 11, 1, 1) and step[8] == (6, 11, 0, 0) and step[9] == (6, 11, 2, 3)
    s = Scene('自訂例子 aabaacaabaab：s[6..10] 與開頭 5 個字元相同，位置 7 沿用 z[1] = 1，位置 8 沿用 z[2] = 0，位置 9 沿用 z[3] = 2 之後再往右比到 3')
    x, y = 66, 46
    m = _Rows(s, text, x, y, 'z')
    win, head = m.top.frame(6, 10), m.top.frame(0, 4, color=C.VM, dash='7 5')
    tw = s.mono((m.top.cx(6) + m.top.cx(10)) / 2, y - 19, '[l, r) = [6, 11)', fs=15, fill=C.V, fw=600)
    th = s.label((m.top.cx(0) + m.top.cx(4)) / 2, y - 19, '開頭的 5 個字元', fs=14, fill=C.V)
    tag = m.g.mono(-12, m.size / 2, 'i = 6', fs=15, fill=C.V, anchor='end', fw=600)
    note = s.label(x, m.val.low + 56, '', fs=16, anchor='start', fw=500, fill=C.INK3)
    link = s.arrow(m.val.cx(1), m.val.low, m.val.cx(7), m.val.low, stroke=C.O, sw=2.2, bend=-46, head=8).hide()

    m.align(6)
    for k in range(5):
        m.mark(k, 'ok')
    m.mark(5, 'bad')
    for k in range(7):
        m.val[k].text(z[k]).style('soft')
    m.val[6].style('warm')
    s.step('自訂的例子已經算到 `z[6]` = 5，中排是對齊位置 6 的同一個 s。紫框 [6, 11) 的 5 個字元，與虛線框內開頭的 5 個字元相同。')

    def start(i):
        """換到下一個 i，找出虛線框內對應的位置與下界，已知相同的格子標成青色。"""
        l, r, low, _ = step[i]
        link.hide()
        note.set(text='')
        m.rest(i - 1)
        m.align(i)
        tag.set(text=f'i = {i}')
        s.phase(700)
        m.val[i - l].style('warm')
        link.to(m.val.cx(i - l), m.val.low, m.val.cx(i), m.val.low, bend=-46).show()
        note.set(text=f'z[{i - l}] = {z[i - l]}，框內還剩 r - i = {r} - {i} = {r - i} 格，較小的是 {low}')
        for k in range(low):
            assert text[i + k] == text[i - l + k] == text[k]
            m.top[i - l + k].style('teal')
        s.phase(700)
        for k in range(low):
            m.mark(k, 'teal')

    start(7)
    s.step('i = 7 在紫框內，對應到虛線框的位置 7 - 6 = 1。`z[1]` = 1 代表 s[1] 與開頭的 s[0] 相同，兩個框的內容相同，所以 s[7] 也與 s[0] 相同，標成青色。')
    m.mark(1, 'bad')
    m.top[2].style('bad')
    m.put(7, 1)
    assert text[8] == text[2] != text[1]
    s.step('下一格 s[8] 與 s[1] 不同，`z[7]` = 1。虛線框內對應的 s[2] 當初也是與 s[1] 不同，`z[1]` 才會停在 1，所以這次比較必定失敗。')
    start(8)
    s.phase(500)
    m.mark(0, 'bad')
    m.top[2].style('bad')
    m.put(8, 0)
    assert text[8] == text[2] != text[0]
    s.step('i = 8 對應到位置 8 - 6 = 2。`z[2]` = 0 代表 s[2] 與 s[0] 不同，所以 s[8] 也與 s[0] 不同，`z[8]` = 0。')
    start(9)
    s.step('i = 9 對應到位置 9 - 6 = 3。`z[3]` = 2 代表 s[3..4] 與開頭的 2 格相同。框內也剩下 2 格，所以 s[9..10] 確定相同，標成青色。')
    m.mark(2, 'ok')
    m.put(9, 3)
    assert text[11] == text[2] and 9 + z[9] == n
    s.step('下一格 s[11] 在紫框外，兩個框沒有提供它的資訊，必須實際比較。s[11] 與 s[2] 都是 b，相同，之後是字串結尾，`z[9]` = 3。')
    link.hide()
    head.hide()
    th.hide()
    m.val[3].style('soft')
    for k in (3, 4):
        m.top[k].style('plain')
    note.set(text='i + z[i] = 9 + 3 = 12，超過原本的 r = 11')
    s.phase(700)
    m.top.fit(win, 9, 11)
    tw.set(text='[l, r) = [9, 12)', x=(m.top.cx(9) + m.top.cx(11)) / 2 - 8)
    s.step('從位置 9 起相同的一段到 11 為止，比原本的紫框更靠右，所以 [l, r) 換成 [9, 12)，之後的位置改為參考這一段。')
    assert step[10] == (9, 12, 1, 1) and step[11] == (9, 12, 0, 0) and z[1] < 12 - 10 and z[2] < 12 - 11
    m.align(9)
    tag.set(text='')
    for k in range(n):
        m.low[k].show(0)
    note.set(text='z[1] = 1 小於 12 - 10 = 2，z[2] = 0 小於 12 - 11 = 1')
    for i in (10, 11):
        m.val[i].text(z[i])
    for i in range(n):
        m.val[i].style('okfill')
    s.step('i = 10 與 i = 11 對應到位置 1 與 2，`z[1]` 與 `z[2]` 都小於框內剩下的格數，結果同樣是 1 與 0。整個 `z` 計算完成。')
    return s


def z():
    """範例的 z。"""
    n, (run, val) = len(TEXT), _z_run(TEXT)
    assert val == Z == _slow(TEXT)[0]
    s = Scene('範例 abaabca 的 z 由左到右依序是 0、0、1、2、0、0、1，最右的相同區段依序是 [2, 3)、[3, 5)、[6, 7)')
    x, y = 66, 46
    m = _Rows(s, TEXT, x, y, 'z')
    win, head = m.top.frame(1, 0), m.top.frame(0, 1, color=C.VM, dash='7 5').hide()
    tw = s.mono(0, y - 19, '', fs=15, fill=C.V, fw=600).hide()
    tag = m.g.mono(-12, m.size / 2, 'i = 1', fs=15, fill=C.V, anchor='end', fw=600)
    note = s.label(x, m.val.low + 50, '', fs=16, anchor='start', fw=500, fill=C.INK3)
    link = s.arrow(m.val.cx(1), m.val.low, m.val.cx(4), m.val.low, stroke=C.O, sw=2.2, bend=-40, head=8).hide()
    m.align(1)
    s.step('上排是 s，中排是同一個 s，開頭對齊位置 i。由左往右比較上下兩格，連續相同的格數就是 `z[i]`，記在下排。`z[0]` 依題意是 0。')
    text = {
        1: 'i = 1：第一格是 b 與 a，不同，`z[1]` = 0。',
        2: 'i = 2：第一格都是 a，第二格是 a 與 b，不同，`z[2]` = 1。紫框 [2, 3) 記錄這段與開頭相同的字元。',
        3: 'i = 3 不在紫框內，從第一格開始比較。ab 與 ab 相同，第三格 c 與 a 不同，`z[3]` = 2。右端更遠，紫框換成 [3, 5)。',
        4: '第一格是 b 與 a，不同，`z[4]` = 0，與虛線框內對應的 s[1] 結果相同。右端沒有超過 5，紫框不變。',
        5: 'i = 5 不在紫框內，從第一格開始比較。c 與 a 不同，`z[5]` = 0。',
        6: 'i = 6：第一格都是 a，之後是字串結尾，`z[6]` = 1。紫框換成 [6, 7)。',
    }
    for i, l, r, low, v in run:
        link.hide()
        head.hide()
        note.set(text='')
        m.rest(i - 1)
        m.align(i)
        tag.set(text=f'i = {i}')
        s.phase(600)
        if i < r:
            assert (i, l, r, low) == (4, 3, 5, 0)
            m.val[i - l].style('warm')
            head.show()
            link.show()
            note.set(text=f'z[{i - l}] = {val[i - l]}，框內還剩 r - i = {r} - {i} = {r - i} 格，較小的是 {low}')
            s.step('i = 4 在紫框內，對應到虛線框的位置 4 - 3 = 1。`z[1]` = 0，框內還剩 1 格，較小的是 0，沒有已知相同的格子。')
        for k in range(low, v):
            m.mark(k, 'ok')
            s.phase(320)
        if i + v < n:
            m.mark(v, 'bad')
        if i < r:
            m.top[i - l].style('bad')
        m.put(i, v)
        if i + v > r and v:
            s.phase(600)
            m.top.fit(win, i, i + v - 1)
            tw.set(text=f'[{i}, {i + v})', x=(m.top.cx(i) + m.top.cx(i + v - 1)) / 2).show()
        s.step(text[i])
    link.hide()
    win.hide()
    tw.hide()
    tag.set(text='')
    for k in range(n):
        m.top[k].style('plain')
        m.low[k].show(0)
        m.val[k].style('okfill')
    s.step('全部算完，`z` 是 0 0 1 2 0 0 1，與範例的第一行輸出相同。')
    return s


def pi():
    """範例的 pi，畫法與 1753 的比對相同。"""
    n, (run, val) = len(TEXT), _pi_run(TEXT)
    assert val == PI == _slow(TEXT)[1]
    s = Scene('範例 abaabca 的 pi 由左到右依序是 0、0、1、1、2、0、1，i = 3 與 i = 5 失配，j 都退回 0')
    x, y = 66, 46
    m = _Rows(s, TEXT, x, y, 'pi')
    ptr = m.top.pointer(1, 'i', up=False)
    vj = s.var(x + n * m.d + 16, y + 4, 'j', 0, w=46, namew=24)

    def show(i, j, cur=None):
        """s[j] 對齊 s[i]，前 j 格是已經相符的部分。"""
        m.align(i - j)
        ptr.move(m.top.cx(i))
        for k in range(j):
            m.mark(k, 'ok')
        if cur:
            m.mark(j, cur)
        vj.set(j, 'soft')

    show(1, 0)
    s.step('上排是 s，中排是同一個 s，下排是 `pi`。`j` 是目前相符的長度，也就是綠色的格數，中排的 s[j] 永遠對齊上排的 s[i]。`pi[0]` = 0。')
    text = {
        (1, 0): 'i = 1、`j` = 0：上排是 b，中排是 a，不同。`j` 已經是 0，沒有更短的可以嘗試，`pi[1]` = 0。',
        (2, 0): 'i = 2、`j` = 0：上下都是 a，`j` 變成 1，`pi[2]` = 1。',
        (3, 1): 'i = 3、`j` = 1：上排是 a，中排是 b，不同，綠色的 1 格無法延長。查橙色的 `pi[0]` = 0，`j` 要退回 0。',
        (3, 0): '`j` = 0，中排往右移，改成 s[0] 對齊 s[3]。上下都是 a，`j` 變成 1，`pi[3]` = 1。',
        (4, 1): 'i = 4、`j` = 1：上下都是 b，綠色的部分延長成 ab，`j` 變成 2，`pi[4]` = 2。',
        (5, 2): 'i = 5、`j` = 2：上排是 c，中排是 a，不同，綠色的 ab 無法延長。查橙色的 `pi[1]` = 0，`j` 要退回 0。',
        (5, 0): '`j` = 0，中排往右移，改成 s[0] 對齊 s[5]。c 與 a 仍然不同，`j` 已經是 0，`pi[5]` = 0。',
        (6, 0): 'i = 6、`j` = 0：上下都是 a，`j` 變成 1，`pi[6]` = 1。',
    }
    said = 0
    for i, seen in run:
        m.rest(i - 1)
        for j in seen:
            m.rest(i - 1)
            show(i, j)
            s.phase(600)
            same = TEXT[i] == TEXT[j]
            m.mark(j, 'ok' if same else 'bad')
            if j != seen[-1]:
                m.val[j - 1].style('warm')
            else:
                s.phase(500)
                vj.set(j + same)
                m.put(i, j + same)
                assert val[i] == j + same
            s.step(text[i, j])
            said += 1
    assert said == len(text)
    ptr.hide()
    vj.hide()
    for k in range(n):
        m.top[k].style('plain')
        m.low[k].show(0)
        m.val[k].style('okfill')
    s.step('全部算完，`pi` 是 0 0 1 1 2 0 1，與範例的第二行輸出相同。')
    return s
