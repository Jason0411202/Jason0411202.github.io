from viz import *

A = [5, 1, 5, 9]
OUT = [1, 4, 5, 8, 9, 12, 13]


def _prefix(a):
    p = [0]
    for v in a:
        p.append(p[-1] ^ v)
    return p


def _rounds(f):
    """與 AC 程式的 fwht 相同，回傳每一輪之後的陣列。"""
    f, out, size, half = list(f), [], len(f), 1
    while half < size:
        for i in range(0, size, 2 * half):
            for j in range(i, i + half):
                u, w = f[j], f[j + half]
                f[j], f[j + half] = u + w, u - w
        out.append(list(f))
        half *= 2
    return out


def _pairs(vals, size):
    """直接列出 XOR 等於 v 的有序數對。"""
    g = [[] for _ in range(size)]
    for a in vals:
        for b in vals:
            g[a ^ b].append((a, b))
    return g


P = _prefix(A)
assert P == [0, 5, 4, 1, 8]


def run():
    s = Scene('範例的前綴值 0、5、4、1、8 兩兩做 XOR，逐列填滿 10 格，每一格對應一個子陣列，共出現 1、4、5、8、9、12、13 七個不同的值')
    n = len(A)
    x, y, w, h, gap = 118, 86, 96, 46, 6
    s.label(x - 14, 15, '陣列', fs=14, fill=C.MUTED, anchor='end')
    arr = s.cells(x, 0, A, size=44, gap=6, style='idle', h=30, fs=17)
    col = [s.mono(x + c * (w + gap) + w / 2, y - 18, f'P{sub(c)} = {P[c]}', fs=15, fill=C.MUTED, fw=600) for c in range(n)]
    row, box, val, small = {}, {}, {}, {}
    for r in range(1, n + 1):
        yy = y + (r - 1) * (h + gap)
        row[r] = s.mono(x - 14, yy + h / 2, f'P{sub(r)} = {P[r]}', fs=15, fill=C.MUTED, anchor='end', fw=600)
        for c in range(r):
            xx = x + c * (w + gap)
            box[r, c] = s.cell(xx, yy, w, h, '', 'ghost')
            val[r, c] = s.mono(xx + w / 2, yy + 17, '', fs=19, fw=700)
            small[r, c] = s.mono(xx + w / 2, yy + 36, '', fs=13, fill=C.INK3)
    y2 = y + n * (h + gap) + 34
    s.label(26, y2 - 14, '出現過的值', fs=14, fill=C.MUTED, anchor='start')
    lit = s.cells(26, y2, list(range(16)), size=38, gap=4, style='plain', h=34, fs=17)
    for c in lit:
        c.t.set(fill=C.FAINT)
    s.step('方格的每一列是右端的 P_r，每一行是左端的 P_{l-1}，格子要填入兩者的 XOR，下方的小字是對應的子陣列。最底下是 0 到 15，出現過的值會點亮。')
    seen, total = set(), 0
    for r in range(1, n + 1):
        for v in seen:
            lit[v].style('ok')
        for q in range(1, r):
            row[q].set(fill=C.MUTED)
            for c in range(q):
                box[q, c].style('ok' if box[q, c].st == 'warm' else box[q, c].st)
                val[q, c].set(fill=C.G if box[q, c].st == 'ok' else C.FAINT)
        for q in range(n):
            arr[q].style('on' if q == r - 1 else 'pale' if q < r - 1 else 'idle')
        row[r].set(fill=C.V)
        new, old, txt = [], [], []
        for c in range(r):
            for q in range(n):
                col[q].set(fill=C.V if q == c else C.MUTED)
            s.phase(420)
            v = P[r] ^ P[c]
            t = 0
            for q in range(c, r):
                t ^= A[q]
            assert t == v                                  # 格子的值就是第 c+1 到第 r 個數的 XOR 和
            total += 1
            fresh = v not in seen
            box[r, c].style('warm' if fresh else 'dim')
            val[r, c].set(text=v, fill=C.O if fresh else C.MUTED)
            small[r, c].set(text=' '.join(map(str, A[c:r])))
            if fresh:
                lit[v].style('warm')
            (new if fresh else old).append(v)
            seen.add(v)
            txt.append(f'{P[r]} XOR {P[c]} = {v}')
        for q in range(n):
            col[q].set(fill=C.MUTED)
        cap = f'以第 {r} 個數 {A[r - 1]} 結尾的子陣列：{"，".join(txt)}。'
        if not old:
            cap += '這個值第一次出現，點亮（橙色）。' if len(new) == 1 else f'{"、".join(map(str, new))} 都是第一次出現，點亮（橙色）。'
        else:
            assert not new
            cap += f'{"、".join(map(str, old))} 都已經出現過，塗成灰色，不會增加新的值。'
        s.step(cap)
    assert sorted(seen) == OUT and total == n * (n + 1) // 2 == 10
    row[n].set(fill=C.MUTED)
    for c in range(n):
        box[n, c].style('ok')
        val[n, c].set(fill=C.G)
    for q in range(n):
        arr[q].style('idle')
    for v in seen:
        lit[v].style('ok')
    s.step('10 個格子恰好是全部 10 個子陣列。綠色是 1、4、5、8、9、12、13 共 7 個不同的值，與範例輸出相同；沒有任何一格是 0，所以 0 不是答案。')
    return s


def g():
    s = Scene('範例的 g(v)：g(0) 是 5，g(1)、g(4)、g(5) 是 4，g(8)、g(9)、g(12)、g(13) 是 2，其他都是 0；除了 v = 0 以外，大於 0 的 v 就是答案')
    size = 16
    cnt = [len(t) for t in _pairs(P, size)]
    f = [int(v in P) for v in range(size)]
    r = _rounds([t * t for t in _rounds(f)[-1]])[-1]
    assert [t // size for t in r] == cnt and [v for v in range(1, size) if cnt[v]] == OUT
    assert cnt[0] == 5
    b = s.bars(20, 134, cnt, unit=20, w=32, gap=11, first=0, fs=17)
    for v in range(size):
        b[v].style('dim' if v == 0 else 'ok' if cnt[v] else 'idle')
    s.mono(6, 151, 'v', fs=15, fill=C.MUTED, anchor='end')
    return s


def fwht():
    s = Scene('N = 8 的例子：前綴值 0、4、5 的 f 經過三輪轉換得到 3 1 3 1 -1 1 -1 1，平方之後再轉換三輪，除以 8 得到 g = 3 2 0 0 2 2 0 0')
    size, vals = 8, _prefix(A[:2])
    assert vals == [0, 5, 4]
    f = [int(v in vals) for v in range(size)]
    first = [f] + _rounds(f)
    second = [[t * t for t in first[-1]]] + _rounds([t * t for t in first[-1]])
    res = [t // size for t in second[-1]]
    pairs = _pairs(sorted(vals), size)
    assert res == [len(t) for t in pairs] == [3, 2, 0, 0, 2, 2, 0, 0]
    w, gap, h, top, dy = 34, 4, 32, 62, 78
    span = size * (w + gap) - gap
    px = [70, 70 + span + 38]
    s.label(px[0] + span / 2, 10, '第一次轉換', fs=15, fw=600)
    s.label(px[1] + span / 2, 10, '第二次轉換', fs=15, fw=600)
    s.label(px[0] - 12, 44, '索引', fs=13, fill=C.MUTED, anchor='end')
    cell, link = [], []
    for p in (0, 1):
        for k in range(size):
            s.mono(px[p] + k * (w + gap) + w / 2, 44, f'{k:03b}', fs=13, fill=C.INK3, fw=600)
        cell.append([[s.cell(px[p] + k * (w + gap), top + r * dy, w, h, '', 'ghost', 16) for k in range(size)] for r in range(4)])
    for r, t in enumerate(('開始', 'len = 1', 'len = 2', 'len = 4')):
        s.mono(px[0] - 12, top + r * dy + h / 2, t, fs=13, fill=C.MUTED, anchor='end', fw=600)
    pick = [[4, 4, 0], [0, 0, 0]]                          # 每一輪說明中舉例的那一對，較小的索引
    for p in (0, 1):
        link.append([])
        for b in range(3):
            lst = []
            for u in range(size):
                if u >> b & 1:
                    continue
                v = u | 1 << b
                for a, c, off, main in ((u, u, -4, 1), (v, u, 6, 1), (u, v, -6, 0), (v, v, 4, 0)):
                    q, t = cell[p][b][a], cell[p][b + 1][c]
                    ex = u == pick[p][b]
                    col = (C.V if main else C.T) if ex else (C.VM if main else C.TM)
                    lst.append(s.arrow(q.cx, q.y + h + 3, t.cx + off, t.y - 4, stroke=col, sw=2.4 if ex else 1.3, head=7 if ex else 5).hide())
            link[p].append(lst)
    mx = px[0] + span + 19
    turn = [s.path(f'M{px[0] + span + 4} {top + 3 * dy + h / 2} H{mx} V{top + h / 2} H{px[1] - 6}', stroke=C.O, sw=2, op=0),
            s.path(f'M{px[1] - 11} {top + h / 2 - 5} L{px[1] - 4} {top + h / 2} L{px[1] - 11} {top + h / 2 + 5}', stroke=C.O, sw=2, op=0),
            s.rect(mx - 11, top + 1.5 * dy - 6, 22, 44, fill=C.PAPER, stroke='none', sw=0, op=0),
            s.label(mx, top + 1.5 * dy + 6, '平', fs=15, fill=C.O, fw=600, op=0),
            s.label(mx, top + 1.5 * dy + 26, '方', fs=15, fill=C.O, fw=600, op=0)]
    y5 = top + 3 * dy + h + 42
    div = [s.arrow(cell[1][3][k].cx, top + 3 * dy + h + 4, cell[1][3][k].cx, y5 - 4, stroke=C.LINE2, sw=1.6).hide() for k in range(size)]
    dlab = s.label(px[1] - 12, y5 + h / 2, 'g', fs=16, fill=C.G, anchor='end', fw=700, mono=True).hide()
    dtxt = s.label(px[1] - 12, y5 - 20, '÷ 8', fs=15, fill=C.INK3, anchor='end', fw=600).hide()
    last = [s.cell(px[1] + k * (w + gap), y5, w, h, '', 'ghost', 16) for k in range(size)]
    note = [s.label(0, y5 - 20 + i * 22, '', fs=14, fill=C.INK3, anchor='start') for i in range(5)]

    def fill(p, r, st='pale'):
        for k, v in enumerate((first, second)[p][r]):
            cell[p][r][k].text(v).style(st if v else 'plain')
            if not v:
                cell[p][r][k].t.set(fill=C.MUTED)

    def role(p, r, b, ex=None):
        """第 b 位是 0 的格子塗紫（u），是 1 的塗青（w）；ex 是舉例的那一對。"""
        for k in range(size):
            hi = k >> b & 1
            strong = ex is not None and k in (ex, ex | 1 << b)
            cell[p][r][k].style(('tealfill' if hi else 'on') if strong else ('teal' if hi else 'pale'))

    fill(0, 0, 'soft')
    s.step('第一列是 `f`：第 0、4、5 格是 1，代表這三個值是前綴值。上方是索引的二進位。接下來依序處理第 0、1、2 位，每一輪往下產生新的一列。')
    say = [
        ['`len` = 1，處理第 0 位：只差第 0 位的兩格配成一對，紫色是 u，青色是 w，往下變成 u + w 與 u - w。例如 100 與 101 的 1、1 變成 2、0。',
         '`len` = 2，處理第 1 位：規則相同，只是配對的兩格相距 2。例如 100 與 110 的 2、0 變成 2、2。',
         '`len` = 4，處理第 2 位：配對的兩格相距 4。例如 000 與 100 的 1、2 變成 3、-1。最下面這一列就是轉換的結果 F。'],
        ['右邊用同樣的規則再轉換一次。`len` = 1：例如 000 與 001 的 9、1 變成 10、8。',
         '`len` = 2：例如 000 與 010 的 10、10 變成 20、0。',
         '`len` = 4：例如 000 與 100 的 20、4 變成 24、16。最下面這一列是 g 的 N = 8 倍。'],
    ]
    for p in (0, 1):
        data = (first, second)[p]
        if p:
            for k in range(size):
                cell[0][2][k].style('dim')
                cell[0][3][k].style('soft')
            for a in link[0][2]:
                a.set(stroke=C.LINE)
            for t in turn:
                t.show()
            s.phase(420)
            fill(1, 0, 'warm')
            for k in range(size):
                assert second[0][k] == first[3][k] ** 2
                cell[1][0][k].style('warm')
            s.step('F 的每一格各自平方，放到右邊的第一列：3 變成 9，-1 變成 1。橙色這一列稱為 G，是 g 轉換之後的樣子。')
            for t in turn:
                t.set(opacity=0.35)
            for k in range(size):
                cell[0][3][k].style('dim')
        for b in range(3):
            if b:
                for k in range(size):
                    cell[p][b - 1][k].style('dim')
                for a in link[p][b - 1]:
                    a.set(stroke=C.LINE)
            u = pick[p][b]
            v = u | 1 << b
            role(p, b, b)
            s.phase(420)
            role(p, b, b, u)
            for a in link[p][b]:
                a.show()
            s.phase(480)
            for k in range(size):
                cell[p][b + 1][k].text(data[b + 1][k])
            role(p, b + 1, b, u)
            old, new = data[b], data[b + 1]
            assert new[u] == old[u] + old[v] and new[v] == old[u] - old[v]
            assert f'{u:03b} 與 {v:03b} 的 {old[u]}、{old[v]} 變成 {new[u]}、{new[v]}' in say[p][b]
            s.step(say[p][b])
    for k in range(size):
        cell[1][2][k].style('dim')
        cell[1][3][k].style('pale' if second[3][k] else 'plain')
        if not second[3][k]:
            cell[1][3][k].t.set(fill=C.MUTED)
    for a in link[1][2]:
        a.set(stroke=C.LINE)
    for a in div:
        a.show()
    dtxt.show()
    s.phase(420)
    dlab.show()
    for k in range(size):
        last[k].text(res[k]).style('dim' if k == 0 else 'ok' if res[k] else 'plain')
        if k == 0:
            last[k].t.set(fill=C.INK3)
        elif not res[k]:
            last[k].t.set(fill=C.MUTED)
    note[0].set(text='直接列出數對來對照：')
    for i, v in enumerate((1, 4, 5)):
        note[i + 1].set(text=f'XOR 是 {v}：' + '、'.join(f'({a}, {b})' for a, b in pairs[v]), fill=C.G)
    note[4].set(text='XOR 是 0：' + '、'.join(f'({a}, {b})' for a, b in pairs[0]))
    s.step('每一格除以 8 就是 g。左下方是直接列出的數對，XOR 是 1、4、5 的各有 2 個，與 g 相同。灰色的 g(0) = 3 是 0、4、5 各與自己配對。')
    return s


def square():
    s = Scene('k = 101 時 0、4、5 的正負號是正、負、正，平方展開成 9 個數對，每一格的正負號都與 a XOR b 自己的正負號相同，因此 XOR 相同的數對合在一起')
    k, vals = 5, [0, 4, 5]

    def sign(v):
        return -1 if bin(v & k).count('1') % 2 else 1

    f = [int(v in vals) for v in range(8)]
    F = _rounds(f)[-1]
    assert F[k] == sum(sign(v) for v in vals) == 1
    # 左邊：每個數與 k 對齊，數出同時為 1 的位元
    x, y, w, h, dy = 62, 58, 34, 30, 38
    s.label(x + 54, 10, '決定正負號', fs=15, fw=600)
    s.label(x + 3 * 38 + 46, 36, '同時為 1', fs=13, fill=C.MUTED)
    s.label(x + 3 * 38 + 112, 36, '正負號', fs=13, fill=C.MUTED)
    for i, v in enumerate([k, 0, 1, 4, 5]):
        yy = y + i * dy + (10 if i else 0)
        s.mono(x - 12, yy + h / 2, 'k' if i == 0 else v, fs=16, anchor='end', fw=600, fill=C.INK if i else C.MUTED)
        for b in range(3):
            both = i and v >> b & 1 and k >> b & 1
            c = s.cell(x + (2 - b) * 38, yy, w, h, v >> b & 1, 'warm' if both else 'plain', 17)
            if not both:
                c.t.set(fill=C.INK if i == 0 else C.MUTED)
        if i:
            c = bin(v & k).count('1')
            s.label(x + 3 * 38 + 46, yy + h / 2, f'{c} 個', fs=15, fill=C.O if c else C.MUTED, fw=600)
            s.cell(x + 3 * 38 + 95, yy, w, h, '+' if sign(v) > 0 else '-', 'soft' if sign(v) > 0 else 'teal', 19)
    s.line(x - 28, y + dy + 1, x + 3 * 38 + 132, y + dy + 1, stroke=C.LINE2, sw=1.4)
    # 右邊：平方展開
    x2, y2, cw, ch, g2 = 446, 92, 76, 44, 6
    s.label(x2 + 1.5 * (cw + g2) - 3, 10, 'F(101) 的平方展開成 9 個數對', fs=15, fw=600)
    s.label(x2 + 1.5 * (cw + g2) - 3, 36, '第二個數 b', fs=13, fill=C.MUTED)
    s.label(x2 - 68, y2 + 1.5 * (ch + g2) - 12, '第一個', fs=13, fill=C.MUTED, anchor='end')
    s.label(x2 - 68, y2 + 1.5 * (ch + g2) + 6, '數 a', fs=13, fill=C.MUTED, anchor='end')
    tot = {}
    for i, a in enumerate(vals):
        t = '+' if sign(a) > 0 else '-'
        s.mono(x2 + i * (cw + g2) + cw / 2, y2 - 24, f'{t}[{a}]', fs=17, fw=700, fill=C.V if sign(a) > 0 else C.T)
        s.mono(x2 - 14, y2 + i * (ch + g2) + ch / 2, f'{t}[{a}]', fs=17, fw=700, anchor='end', fill=C.V if sign(a) > 0 else C.T)
        for j, b in enumerate(vals):
            sg = sign(a) * sign(b)
            assert sg == sign(a ^ b)
            tot[a ^ b] = tot.get(a ^ b, 0) + sg
            s.cell(x2 + j * (cw + g2), y2 + i * (ch + g2), cw, ch, f'{"+" if sg > 0 else "-"}[{a ^ b}]', 'soft' if sg > 0 else 'teal', 18)
    assert tot == {0: 3, 4: -2, 5: 2, 1: -2} and sum(tot.values()) == F[k] ** 2 == 1
    s.label(x2 + 1.5 * (cw + g2) - 3, y2 + 3 * (ch + g2) + 14, 'XOR 相同的格子合起來：', fs=14, fill=C.INK3)
    s.mono(x2 + 1.5 * (cw + g2) - 3, y2 + 3 * (ch + g2) + 38, 'g(0) - g(1) - g(4) + g(5)', fs=16, fw=600)
    return s


def zero():
    s = Scene('比較兩個例子：前綴值 0、5、4、1、8 沒有重複，0 不是答案；陣列 5 1 1 的前綴值 0、5、4、5 中 5 出現兩次，兩個 5 之間的子陣列 1 1 的 XOR 是 0，所以 0 是答案')
    dx, w, h = 84, 44, 36
    for q, a in enumerate((A, [5, 1, 1])):
        p = _prefix(a)
        y = 26 + q * 150
        zero_ok = len(set(p)) < len(p)
        assert zero_ok == (q == 1)
        s.label(0, y + h / 2 - 11, '範例' if q == 0 else '自訂', fs=15, fw=600, anchor='start')
        s.label(0, y + h / 2 + 11, '陣列', fs=15, fw=600, anchor='start')
        x = 66
        for i, v in enumerate(p):
            same = p.count(v) > 1
            s.mono(x + i * dx + w / 2, y - 14, f'P{sub(i)}', fs=14, fill=C.MUTED)
            c = s.cell(x + i * dx, y, w, h, v, 'ok' if same else 'plain', 19)
            if i:
                s.arrow(x + (i - 1) * dx + w + 4, y + h / 2, x + i * dx - 4, y + h / 2, stroke=C.LINE2, sw=1.6)
                s.mono(x + (i - 1) * dx + w + 20, y + h / 2 - 12, a[i - 1], fs=15, fill=C.V, fw=600)
        if zero_ok:
            i, j = 1, 3
            assert p[i] == p[j]
            s.brace(x + i * dx + w + 4, x + j * dx - 4, y + h + 8, f'子陣列 {" ".join(map(str, a[i:j]))} 的 XOR 是 0', color=C.G, fs=15)
        else:
            s.label(x + 2 * dx + w / 2, y + h + 24, '五個前綴值兩兩不同', fs=15, fill=C.MUTED)
        g0 = len(set(p))
        rx = 500
        s.mono(rx, y - 4, f'g(0) = {g0}', fs=16, anchor='start', fw=600)
        most = max(p, key=p.count)
        s.mono(rx, y + 22, f'freq[{most}] = {p.count(most)}' if zero_ok else 'freq 最大是 1', fs=16, anchor='start', fw=600, fill=C.G if zero_ok else C.INK)
        s.label(rx, y + 50, '0 是答案' if zero_ok else '0 不是答案', fs=17, anchor='start', fw=700, fill=C.G if zero_ok else C.R)
        if q == 0:
            s.line(0, y + 98, 660, y + 98, stroke=C.LINE, dash='4 5')
    return s
