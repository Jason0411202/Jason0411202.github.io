"""3308 Graph Coloring：每種顏色是一個獨立集，dp[s] 是點集 s 最少能分成幾個獨立集。"""
from itertools import product

from viz import C, Scene

N = 4
EDGES = [(0, 1), (1, 2), (2, 3), (3, 0)]  # 範例的邊，編號已經減 1
OUT = [1, 2, 1, 2]
POS = {0: (40, 44), 1: (160, 44), 2: (160, 164), 3: (40, 164)}
INKS = [('soft', C.V), ('teal', C.T), ('warm', C.O)]


def _solve(n, edges):
    """與 AC 程式相同，回傳 (adj, indep, dp, pick, 每一步取出的組, 顏色)。"""
    adj = [0] * n
    for a, b in edges:
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    full = 1 << n
    indep, dp, pick = [True] + [False] * (full - 1), [0] * full, [0] * full
    for s in range(1, full):
        v = (s & -s).bit_length() - 1
        rest = s ^ (1 << v)
        indep[s] = indep[rest] and adj[v] & rest == 0
    for s in range(1, full):
        low = s & -s
        rest = s ^ low
        dp[s], pick[s] = dp[rest] + 1, low
        sub = rest
        while sub > 0:
            g = sub | low
            if indep[g] and dp[s ^ g] + 1 < dp[s]:
                dp[s], pick[s] = dp[s ^ g] + 1, g
            sub = (sub - 1) & rest
    s, take, color = full - 1, [], [0] * n
    while s:
        take.append(pick[s])
        for v in range(n):
            if pick[s] >> v & 1:
                color[v] = len(take)
        s ^= pick[s]
    return adj, indep, dp, pick, take, color


def _brute(n, edges):
    """枚舉每個點的顏色，回傳最少的顏色數。"""
    for k in range(1, n + 1):
        if any(all(c[a] != c[b] for a, b in edges) for c in product(range(k), repeat=n)):
            return k


ADJ, INDEP, DP, PICK, TAKE, COLOR = _solve(N, EDGES)
assert COLOR == OUT and max(COLOR) == _brute(N, EDGES) == 2 and TAKE == [0b0101, 0b1010]


def _bin(s, n=N):
    return format(s, f'0{n}b')


def _set(s, n=N):
    return '{' + ', '.join(str(v) for v in range(n) if s >> v & 1) + '}'


def groups():
    """自訂的 6 個點：三種顏色就是三個獨立集。"""
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (0, 2), (3, 5), (1, 4)]
    color = _solve(6, edges)[5]
    assert max(color) == _brute(6, edges) == 3 and all(color[a] != color[b] for a, b in edges)
    s = Scene('自訂的 6 個點用三種顏色塗色，同色的點之間沒有邊，三種顏色對應三組點')
    pos = {0: (110, 40), 1: (230, 40), 2: (290, 134), 3: (230, 228), 4: (110, 228), 5: (50, 134)}
    g = s.graph(pos, edges, r=21, fs=18, edge='ink', names={v: v + 1 for v in pos})
    for v in pos:
        g[v].style(INKS[color[v] - 1][0])
    s.arrow(344, 134, 400, 134, stroke=C.INK3, sw=2.2, head=9)
    for k, (st, col) in enumerate(INKS):
        y = 24 + k * 78
        s.rect(430, y, 150, 60, fill=C.PAPER2, stroke=C.LINE2, sw=1.4, rx=10)
        team = [v for v in pos if color[v] == k + 1]
        for i, v in enumerate(team):
            s.cell(505 + (i - (len(team) - 1) / 2) * 62 - 20, y + 10, 40, 40, v + 1, st, 18, rx=20)
        s.label(600, y + 30, f'顏色 {k + 1}', fs=16, fw=600, fill=col, anchor='start')
    return s


def indep():
    """用位元檢查編號最小的點與其他點有沒有邊。"""
    s = Scene('範例的四個點編號 0 到 3，點 0 的鄰居是 1 與 3，adj[0] 是 1010。點集 0101 去掉點 0 之後是 0100，與 1010 做 AND 得到 0，是獨立集；點集 1101 去掉點 0 之後是 1100，做 AND 得到 1000，不是獨立集')
    pos = {v: (x, y + 26) for v, (x, y) in POS.items()}
    g = s.graph(pos, EDGES, r=20, fs=18, edge='ink')
    g[0].style('on')
    for v in (1, 3):
        g[v].style('soft')
    w, h, gap = 38, 34, 4
    for k, m in enumerate((0b0101, 0b1101)):
        rest, x = m ^ 1, 316 + k * 256
        both = ADJ[0] & rest
        assert INDEP[m] == (both == 0 and INDEP[rest]) == (k == 0)
        for i in range(4):
            s.mono(x + i * (w + gap) + w / 2, 14, 3 - i, fs=15, fill=C.MUTED)
        rows = [('s', m, 'soft'), ('rest', rest, 'soft'), ('adj[0]', ADJ[0], 'teal'), ('AND', both, 'bad')]
        for r, (name, val, st) in enumerate(rows):
            y = 28 + r * (h + 10) + (8 if r == 3 else 0)
            s.mono(x - 10, y + h / 2, name, fs=15, fill=C.INK3, anchor='end')
            for i, b in enumerate(_bin(val)):
                s.cell(x + i * (w + gap), y, w, h, b, st if b == '1' else 'dim', 17)
        s.line(x - 2, 28 + 3 * (h + 10) - 1, x + 4 * (w + gap), 28 + 3 * (h + 10) - 1, stroke=C.LINE2, sw=1.6)
        s.label(x + 82, 226, '沒有共同的 1，是獨立集' if both == 0 else '點 0 與點 3 相鄰', fs=15, fw=600, fill=C.G if both == 0 else C.R)
    return s


def choose():
    """s = 1111 時，列出包含點 0 的八種 g。"""
    s = Scene('點集 1111 中編號最小的點是 0，包含點 0 的 g 有八種，只有 {0} 與 {0, 2} 是獨立集。取 {0} 時總共 3 組，取 {0, 2} 時總共 2 組')
    full, best = 15, []
    for k in range(8):
        m = k << 1 | 1
        x, y = 14 + k % 4 * 182, 4 + k // 4 * 184
        good = INDEP[m]
        val = DP[full ^ m] + 1
        best += [val] if good else []
        s.rect(x, y, 170, 172, fill=C.GL if good and val == DP[full] else C.PAPER2, stroke=C.GM if good and val == DP[full] else C.LINE2, sw=1.4, rx=10)
        pos = {v: (x + 55 + (v in (1, 2)) * 60, y + 32 + (v in (2, 3)) * 60) for v in range(N)}
        g = s.graph(pos, EDGES, r=15, fs=15, edge='idle')
        for a, b in EDGES:
            if m >> a & 1 and m >> b & 1:
                g.edge(a, b).style('bad')
        for v in pos:
            g[v].style('on' if m >> v & 1 else 'plain')
        s.mono(x + 85, y + 124, f'g = {_set(m)}', fs=15, fw=600)
        s.label(x + 85, y + 150, f'1 + {val - 1} = {val} 組' if good else '組內有邊', fs=15, fw=600, fill=(C.G if val == DP[full] else C.INK3) if good else C.R)
    assert sorted(best) == [2, 3] and DP[full] == 2
    return s


def submask():
    """rest = 1101 時，由大到小走過所有非空子集。"""
    rest, steps, m = 0b1101, [], 0b1101
    while m:
        steps.append(m)
        m = (m - 1) & rest
    assert steps == [v for v in range(rest, 0, -1) if v & rest == v] and len(steps) == 7
    s = Scene('rest 是 1101 時，sub 依序是 1101、1100、1001、1000、0101、0100、0001，每次減 1 再與 rest 做 AND')
    w, h, gap, x = 46, 38, 6, 150

    def row(y, name, val, st):
        s.mono(x - 14, y + h / 2, name, fs=16, fill=C.INK3, anchor='end')
        return [s.cell(x + i * (w + gap), y, w, h, b, st if b == '1' else 'dim', 18) for i, b in enumerate(_bin(val))]

    def put(cells, val, st, blank=False):
        for c, b in zip(cells, _bin(val)):
            c.text('' if blank else b)
            c.style('idle' if blank else st if b == '1' else 'dim')

    a = row(10, 'sub', rest, 'soft')
    b = row(62, 'sub - 1', 0, 'warm')
    r = row(114, 'rest', rest, 'teal')
    s.line(x - 4, 162, x + 4 * (w + gap), 162, stroke=C.LINE2, sw=1.6)
    d = row(172, 'AND', 0, 'ok')
    put(b, 0, 'warm', True)
    put(d, 0, 'ok', True)
    assert r
    s.label(430, 22, '走過的子集', fs=15, fill=C.MUTED, anchor='start')
    seen = [s.mono(430 + 84 * (k % 3), 52 + 34 * (k // 3), '', fs=18, fw=700, anchor='start', fill=C.V) for k in range(7)]
    s.step('以 `rest` = 1101 為例，`sub` 從 `rest` 本身開始。每一列由左到右是第 3 到第 0 個位元。')
    for k, m in enumerate(steps):
        nxt = (m - 1) & rest
        put(a, m, 'soft')
        put(b, m - 1, 'warm')
        put(d, nxt, 'ok')
        seen[k].set(text=_bin(m))
        text = [
            '1101 減 1，最右邊的 1 變成 0，得到 1100。它的 1 都在 `rest` 裡，AND 之後不變。',
            '1100 減 1 是 1011：最低位的 1 變成 0，右邊的位元全部變成 1。AND 去掉 `rest` 沒有的第 1 個位元，得到 1001。',
            '1001 減 1 得到 1000，AND 之後不變。',
            '1000 減 1 是 0111，AND 去掉第 1 個位元，得到 0101。',
            '0101 減 1 得到 0100，AND 之後不變。',
            '0100 減 1 是 0011，AND 去掉第 1 個位元，得到 0001。',
            '0001 減 1 得到 0，結束。七個非空子集都走過一次，而且由大到小。',
        ][k]
        s.step(text)
    return s


def run():
    """範例推演：s 由小到大填 dp，再由 pick 還原顏色。"""
    s = Scene('範例的 16 個點集依序填入 dp。獨立集的 dp 是 1，其餘是 2。最後從 1111 取出 0101 塗顏色 1、再取出 1010 塗顏色 2，輸出 1 2 1 2')
    pos = {v: (x + 4, y + 4) for v, (x, y) in POS.items()}
    g = s.graph(pos, EDGES, r=20, fs=18, edge='idle')
    w, h, x0, y0, dx, dy = 72, 34, 300, 24, 96, 66
    cell = {}
    for m in range(16):
        x, y = x0 + m % 4 * dx, y0 + m // 4 * dy
        s.mono(x + w / 2, y - 11, _bin(m), fs=15, fill=C.INK3)
        cell[m] = s.cell(x, y, w, h, '', 'idle', 18)
    head = s.mono(104, 214, '', fs=17, fw=700)
    calc = s.label(104, 244, '', fs=15, fw=600, fill=C.INK3)
    done = {0}
    cell[0].text(0)
    s.step('四個點改成編號 0 到 3。右邊是 16 個點集，上方是二進位，方格內要填入 `dp`。空集合不需要任何一組，`dp[0]` = 0。')

    def fill(*ms):
        """填入這些點集的 dp，之前填好的改回普通樣式。"""
        for m in done:
            cell[m].style('plain')
        for m in ms:
            cell[m].text(DP[m])
            cell[m].style('soft')
            done.add(m)

    def look(m):
        """左圖標出點集 m：深紫色是取出的一組，橙色是剩下的點，右邊標出用到的方格。"""
        rest = m ^ PICK[m]
        assert DP[m] == DP[rest] + 1 and rest in done
        for a, b in EDGES:
            g.edge(a, b).style('ink' if m >> a & 1 and m >> b & 1 else 'dim')
        for v in pos:
            g[v].style('on' if PICK[m] >> v & 1 else 'warm' if m >> v & 1 else 'dim')
        cell[m].style('on')
        cell[rest].style('warm')
        head.set(text=f's = {_bin(m)}')
        calc.set(text=f'取出 {_set(PICK[m])}，剩下' + (' ' + _set(rest) if rest else '空集合'))

    fill(1, 2)
    look(2)
    s.step('依 s 由小到大計算。0001 與 0010 都只有一個點，自己一組，剩下空集合，`dp` = 0 + 1 = 1。')
    fill(3)
    look(3)
    s.step('0011 的點 0 與點 1 相鄰，不能同一組。取出點 0 之後剩下 0010，`dp` = 1 + 1 = 2。')
    fill(4, 5)
    look(5)
    s.step('0101 的點 0 與點 2 不相鄰，可以同一組，一次全部取出，`dp` = 0 + 1 = 1。')
    fill(6, 7)
    look(7)
    s.step('0111 取出點 0 與點 2 這一組，剩下 0010，`dp` = 1 + 1 = 2。只取出點 0 時剩下 0110，要 3 組，比較差。')
    fill(8, 9, 10, 11, 12, 13, 14)
    look(10)
    s.step('同樣的方式填到 1110。其中 1010 的點 1 與點 3 不相鄰，`dp` = 1；1001、1011、1100、1101、1110 都是 2。')
    fill(15)
    look(15)
    s.step('1111 就是前面列出的八種選擇，最好的是取出 0101，剩下 1010，`dp` = 1 + 1 = 2。答案是 2 種顏色。')
    left = 15
    say = [
        '還原顏色。`pick[1111]` = 0101，把點 0 與點 2 塗上顏色 1，s 變成 1111 ^ 0101 = 1010。',
        '`pick[1010]` = 1010，把點 1 與點 3 塗上顏色 2，s 變成 0，結束。依點 0 到 3 輸出 1 2 1 2。',
    ]
    for a, b in EDGES:
        g.edge(a, b).style('ink')
    for v in pos:
        g[v].style('plain')
    for k, m in enumerate(TAKE):
        assert PICK[left] == m
        fill()
        cell[left].style('on')
        for v in pos:
            if m >> v & 1:
                g[v].style(INKS[k][0])
        head.set(text=f's = {_bin(left)}')
        calc.set(text=f'{_set(m)} 塗上顏色 {k + 1}')
        left ^= m
        s.step(say[k])
    return s
