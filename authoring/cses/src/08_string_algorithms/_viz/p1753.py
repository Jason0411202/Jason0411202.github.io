"""1753 String Matching：模式字串在文字下方往右滑，比對失敗時依 pi 退回，文字的指標不回頭。"""
from viz import C, Scene


def _prefix(p):
    pi = [0] * len(p)
    for i in range(1, len(p)):
        j = pi[i - 1]
        while j > 0 and p[i] != p[j]:
            j = pi[j - 1]
        if p[i] == p[j]:
            j += 1
        pi[i] = j
    return pi


def _count(t, p):
    """暴力法，用來核對。"""
    return sum(t[i:i + len(p)] == p for i in range(len(t)))


class _Match:
    """上排文字 t、下排模式字串 p（連同 pi 一起左右滑動）、右側 j 與 counter。"""

    def __init__(self, s, t, p, x, y, size, gap, vx, name='自訂例子'):
        self.s, self.t, self.p, self.pi, self.x, self.y, self.d = s, t, p, _prefix(p), x, y, size + gap
        self.top = s.arr(x, y, list(t), first=0, size=size, gap=gap, name='t', fs=18)
        self.ptr = self.top.pointer(0, 'i', up=False)
        self.g = s.g(x, y + size + 34)
        self.low = self.g.arr(0, 0, list(p), first=0, size=size, gap=gap, name='p', index=False, fs=18)
        self.g.mono(-12, size + 17, 'pi', fs=15, fill=C.MUTED, anchor='end')
        self.num = [self.g.mono(self.low.cx(i), size + 17, v, fs=16, fill=C.INK3, fw=600) for i, v in enumerate(self.pi)]
        self.j = s.var(vx, y + 4, 'j', 0, w=44, namew=74)
        self.c = s.var(vx, y + 48, 'counter', 0, w=44, namew=74)

    def show(self, i, j, cur=None, hot=None):
        """文字讀到 i、相符長度 j：p[j] 對齊 t[i]（cur 是 'on'、'bad'、'ok' 或 None），hot 是要標橙色的 pi 索引。"""
        self.g.move(self.x + (i - j) * self.d)
        self.ptr.move(self.top.cx(i))
        for k, c in enumerate(self.top):
            c.style('ok' if i - j <= k < i else 'idle')
        for k, c in enumerate(self.low):
            c.style('ok' if k < j else 'plain')
        if cur:
            self.top[i].style(cur)
            self.low[j].style(cur)
        for k, x in enumerate(self.num):
            x.set(fill=C.O if k == hot else C.INK3)
        self.j.set(j, 'soft')


def border():
    """失配之後，哪些長度可能還相符。"""
    t, p, i, j = 'abaab', 'abab', 3, 3
    pi = _prefix(p)
    assert t[:j] == p[:j] and t[i] != p[j]
    s = Scene('p 的前 3 個字元 aba 相符、第 4 個字元失配之後，長度 2 要求 ba 等於 ab，不成立；長度 1 要求 a 等於 a，成立')
    size, gap, x = 40, 4, 40
    d = size + gap
    top = s.arr(x, 30, list(t[:i + 1]), first=0, size=size, gap=gap, name='t', fs=18)
    top.style(0, 2, 'ok')
    top[3].style('bad')
    y = 124
    for L in (3, 2, 1):
        fit = t[i - L:i] == p[:L]
        row = s.arr(x + (i - L) * d, y, list(p), first=0, size=size, gap=gap, index=False, fs=18, name='p')
        for k in range(L):
            row[k].style('ok' if fit else 'bad')
        if L == 3:
            row[3].style('bad')
        text = {3: '長度 3：前 3 個字元相符，第 4 個字元失配', 2: '長度 2：需要 ab 等於 ba，不成立',
                1: '長度 1：需要 a 等於 a，成立'}[L]
        assert fit == (L != 2)
        s.mark(342, y + size / 2, L == 1)
        s.label(360, y + size / 2, text, fs=15, fill=C.G if L == 1 else C.INK3, anchor='start', fw=600 if L == 1 else None)
        y += size + 18
    assert pi[j - 1] == 1
    s.line(x + i * d - gap / 2, 20, x + i * d - gap / 2, y - 10, stroke=C.LINE2, sw=1.6, dash='5 5')
    return s


def slide():
    """自訂例子：t = abaababab、p = abab，包含兩次往回跳與一次重疊的出現。"""
    t, p = 'abaababab', 'abab'
    s = Scene('自訂例子：在 abaababab 中找 abab，失配時 p 依 pi 往右滑，第一次完整相符之後保留 ab 繼續比對，共找到 2 次')
    m = _Match(s, t, p, 60, 60, 44, 4, 520)
    pi = m.pi
    assert pi == [0, 0, 1, 2]
    j = counter = 0
    found = []

    def bar(a):
        """在文字上方標出一次完整的出現。"""
        found.append(a)
        k = len(found)
        y = 16 - 9 * (k - 1)
        s.path(f'M{m.top.x + a * m.d} {y} H{m.top.x + (a + len(p)) * m.d - 4}', stroke=C.G, sw=4, cap='round')

    m.show(0, 0)
    s.step('自訂例子：上排是文字 t，下排是模式字串 p，p 下方是 `pi`。比較時 p[j] 對齊目前讀到的 t[i]，綠色是已經相符的 j 個字元。')
    cap = {
        2: 't 的前 3 個字元 a、b、a 都與 p 相符，`j` = 3，p 維持在原位。接著比較 t[3] 與 p[3]。',
        6: '接著 t[4]、t[5]、t[6] 都相符，`j` = 4，p 完整出現一次，`counter` = 1，上方的綠線標出位置。',
        8: 't[7] 與 t[8] 也相符，`j` 再次達到 4，`counter` = 2。兩條綠線重疊的 ab 被兩次出現共用。',
    }
    for i, ch in enumerate(t):
        while j > 0 and ch != p[j]:
            m.show(i, j, 'bad', j - 1)
            k = pi[j - 1]
            text = {3: 't[3] = a，p[3] = b，失配。`j` = 3，查橙色的 `pi[2]` = 1：相符的 aba 之中，只有長度 1 的 a 還能沿用。',
                    1: '`j` 變成 1，p 往右滑 2 格，t[2] 的 a 仍對齊 p[0]。再比較 t[3] = a 與 p[1] = b，又失配，查 `pi[0]` = 0。'}[j]
            s.step(text)
            j = k
        assert j == 0 or ch == p[j]
        m.show(i, j, 'on')
        if i == 3:
            s.phase(700)
        if ch == p[j]:
            j += 1
        if i == 3:
            assert j == 1
            m.show(i, 0, 'ok')
            m.j.set(1, 'soft')
            s.step('`j` 變成 0，p 再往右滑 1 格。t[3] = a 等於 p[0]，`j` = 1。第 3 步以來 i 一直停在 3，沒有往回移動。')
            continue
        if j == len(p):
            counter += 1
            m.show(i, j - 1, 'ok')
            m.j.set(j, 'soft')
            m.c.set(counter, 'ok')
            bar(i - len(p) + 1)
            s.step(cap[i])
            m.c.set(style='soft')
            if i + 1 < len(t):
                m.show(i, j - 1, 'ok', len(p) - 1)
                m.j.set(j, 'soft')
                s.phase(700)
                j = pi[-1]
                m.show(i + 1, j)
                m.num[-1].set(fill=C.O)
                s.step('完整相符後不歸零，而是退到 `pi[3]` = 2：剛找到的 abab 結尾的 ab，正好是下一次出現的開頭。p 往右滑 2 格。')
            else:
                j = pi[-1]
        elif i in cap:
            m.show(i + 1, j)
            s.step(cap[i])
        elif i > 3:
            m.show(i, j - 1, 'ok')
            m.j.set(j, 'soft')
            s.phase(380)
    assert counter == 2 == _count(t, p) and found == [3, 5]
    for c in m.top:
        c.style('idle')
    m.top.style(3, 8, 'ok')
    m.g.hide()
    m.j.set(j, 'soft')
    m.c.set(counter, 'okfill')
    s.step('文字讀完，共出現 2 次，分別從 t[3] 與 t[5] 開始。整個過程中 i 只往右走，p 也只往右滑。')
    return s


def run():
    """範例。"""
    t, p, want = 'saippuakauppias', 'pp', 2
    s = Scene('範例：在 saippuakauppias 中找 pp，字元 p 出現在 t[3]、t[4]、t[10]、t[11]，兩次完整相符，counter 為 2')
    m = _Match(s, t, p, 44, 60, 32, 4, 484)
    m.j.g.move(150, m.y + 138)
    m.c.g.move(300, m.y + 138)
    pi = m.pi
    assert pi == [0, 1]
    m.show(0, 0)
    s.step('範例：上排是文字 t，下排是模式字串 p = pp，它的 `pi` 是 0、1。每讀一個字元，就把它與 p[j] 比較。')
    j = counter = 0
    skip = {2: 't[0] 到 t[2] 是 s、a、i，都不等於 p[0]，`j` 一直是 0，p 每次往右滑 1 格。',
            9: 't[6] 到 t[9] 是 a、k、a、u，都不等於 p[0]，`j` 維持 0。',
            14: '最後的 a、s 也不等於 p[0]。文字讀完，`counter` = 2，與範例輸出相同。'}
    for i, ch in enumerate(t):
        if j > 0 and ch != p[j]:
            m.show(i, j, 'bad', j - 1)
            s.phase(800)
            j = pi[j - 1]
            assert j == 0 and ch != p[0]
            m.show(i, j, 'bad')
            s.step({5: 't[5] = u，與 p[1] 不同，`j` 退到 `pi[0]` = 0；u 也不等於 p[0]，`j` 維持 0，讀下一個字元。',
                    12: 't[12] = i，與 p[1] 不同，`j` 退到 0；i 也不等於 p[0]。'}[i])
            continue
        if ch == p[j]:
            m.show(i, j, 'ok')
            j += 1
            m.j.set(j, 'soft')
            if j == len(p):
                counter += 1
                m.c.set(counter, 'ok')
                a = m.top.cx(i - 1) - 16
                s.path(f'M{a} 20 H{a + 68}', stroke=C.G, sw=4, cap='round')
                s.step({4: 't[4] = p 等於 p[1]，`j` = 2，完整相符，`counter` = 1。之後 `j` 退到 `pi[1]` = 1，保留最後一個 p。',
                        11: 't[11] = p 等於 p[1]，`j` = 2，`counter` = 2。`j` 同樣退到 `pi[1]` = 1。'}[i])
                m.c.set(style='soft')
                j = pi[-1]
            else:
                s.step({3: 't[3] = p 等於 p[0]，`j` = 1。', 10: 't[10] = p 等於 p[0]，`j` = 1。'}[i])
            continue
        m.show(i, j, 'bad')
        if i in skip:
            if i == 14:
                m.c.set(counter, 'okfill')
                for c in m.top:
                    c.style('idle')
                for a in (3, 4, 10, 11):
                    m.top[a].style('ok')
                m.g.hide()
            s.step(skip[i])
        else:
            s.phase(300)
    assert counter == want == _count(t, p)
    return s
