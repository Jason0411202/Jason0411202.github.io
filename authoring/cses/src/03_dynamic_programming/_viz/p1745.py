from viz import *

COINS = [4, 2, 5, 2]
SUM = sum(COINS)


def _rows():
    """rows[i]：考慮完前 i 枚硬幣之後的 can 陣列，與 AC 程式相同。"""
    can = [True] + [False] * SUM
    rows = [can[:]]
    for x in COINS:
        for s in range(SUM - x, -1, -1):
            if can[s]:
                can[s + x] = True
        rows.append(can[:])
    return rows


ROWS = _rows()
ANSWER = [s for s in range(1, SUM + 1) if ROWS[-1][s]]
assert ANSWER == [2, 4, 5, 6, 7, 8, 9, 11, 13]


def run():
    """每一列多考慮一枚硬幣：上一列直接保留，再整列往右移一份疊上去。"""
    n = len(COINS)
    s = Scene('依序考慮 4、2、5、2 四枚硬幣：每一列把上一列湊得出的金額直接保留，再整批往右移動這枚硬幣的面額疊上去；最後湊得出 2、4、5、6、7、8、9、11、13 共 9 種金額')
    t = s.table(0, 0, [[''] * (SUM + 1) for _ in range(n + 1)], w=37, h=34, gap=6, gapy=42, first=(0, 0), style='ghost', fs=16,
                headfs=14, rows=['還沒有硬幣'] + [f'加入 {x} 元' for x in COINS], cols=list(range(SUM + 1)))
    s.label(t.x - 10, -4, '金額 s', fs=14, anchor='end', fill=C.MUTED)
    end_t = s.label((t.x + t.right) / 2, t.bottom + 28, '', fs=17, fw=700, fill=C.G)

    def base(i):
        """第 i 列先全部標成湊不出來。"""
        for j in range(SUM + 1):
            t[i, j].style('dim')

    base(0)
    t[0, 0].text(0).style('ok')
    s.step('每一列多加入一枚硬幣。綠色是湊得出的金額，灰色是湊不出來的金額，空白的列還沒計算。還沒有硬幣時，只湊得出 0。')

    def keep(i):
        """不用這枚硬幣：上一列湊得出的金額原封不動留下來。"""
        base(i)
        for r in range(i):
            for j in range(SUM + 1):
                t[r, j].style('ok' if ROWS[r][j] else 'dim')
        fly = [(j, s.cell(t[i - 1, j].x, t[i - 1, j].y, t.w, t.h, j, 'ok', 16, 5).hide()) for j in range(SUM + 1) if ROWS[i - 1][j]]
        s.phase(60)
        for j, c in fly:
            c.show()
        s.phase(30)
        for j, c in fly:
            c.move(y=t[i, j].y)
        s.phase(620)
        for j, c in fly:
            c.hide()
            t[i, j].text(j).style('ok')

    def shift(i):
        """用這枚硬幣：上一列湊得出的金額整批往右移 x 格。落在已經亮起的格子就重疊，落在灰色格子就是新的金額。"""
        x = COINS[i - 1]
        src = [j for j in range(SUM + 1) if ROWS[i - 1][j]]
        lines, fly = [], []
        for j in reversed(src):
            p, q = t[i - 1, j], t[i, j + x]
            new = not ROWS[i - 1][j + x]
            c = s.cell(p.x, p.y, t.w, t.h, j, 'warm', 16, 5).hide()
            fly.append((j, new, c))
        s.phase(30)
        for j, new, c in fly:
            c.show()
        s.phase(260)
        for j, new, c in fly:
            c.move(t[i, j + x].x, t[i, j + x].y)
            c.text(j + x)
        s.phase(900)
        for j, new, c in fly:
            c.hide()
            if new:
                t[i, j + x].text(j + x).style('warm')
            p, q = t[i - 1, j], t[i, j + x]
            lines.append(s.arrow(p.cx + 3, p.y + t.h + 3, q.cx - 3, q.y - 4, stroke=C.O if new else C.OM, sw=1.8, head=6))
        return lines

    def check(i):
        assert all((t[i, j].t.text != '') == ROWS[i][j] for j in range(SUM + 1))

    keep(1)
    s.step('第 1 枚是 4 元。不用這枚硬幣時，上一列湊得出的金額照樣湊得出來，所以 0 直接留到這一列。')
    ln = shift(1)
    check(1)
    s.step('用這枚硬幣時，每個湊得出的金額都多 4 元，也就是往右移 4 格。0 移到 4，橙色是新增的金額。')

    def coin(i, cap):
        for a in ln:
            a.hide()
        keep(i)
        out = shift(i)
        check(i)
        s.step(cap)
        return out

    ln = coin(2, '第 2 枚是 2 元。上一列的 0、4 直接保留，再各往右移 2 格，新增 2 與 6。')
    ln = coin(3, '第 3 枚是 5 元。上一列的 0、2、4、6 直接保留，再各往右移 5 格，新增 5、7、9、11。')
    src = [j for j in range(SUM + 1) if ROWS[3][j]]
    assert len(src) == 8 and sum(ROWS[3][j + 2] for j in src) == 6 and [j + 2 for j in src if not ROWS[3][j + 2]] == [8, 13]
    ln = coin(4, '第 4 枚又是 2 元。8 個金額各往右移 2 格，淺色箭頭的 6 個落在原本就湊得出的金額，重疊的格子仍然只算一種；新增的是 8 與 13。')
    for a in ln:
        a.hide()
    for j in range(SUM + 1):
        t[n, j].style('okfill' if j in ANSWER else 'dim')
    end_t.set(text=f'湊得出的金額共 {len(ANSWER)} 種')
    s.step('四枚硬幣都加入完畢，看最後一列。金額 0 沒有用到任何硬幣，不算在答案內；深綠色的 9 個金額就是答案。')
    return s


def order():
    """只有第 1 枚硬幣 4 元時，兩種更新方向的結果。"""
    x = COINS[0]
    down, up = [True] + [False] * SUM, [True] + [False] * SUM
    d_set, u_set = [], []
    for s_ in range(SUM - x, -1, -1):
        if down[s_]:
            down[s_ + x] = True
            d_set.append((s_, s_ + x))
    for s_ in range(0, SUM - x + 1):
        if up[s_]:
            up[s_ + x] = True
            u_set.append((s_, s_ + x))
    assert d_set == [(0, 4)] and u_set == [(0, 4), (4, 8), (8, 12)]
    s = Scene('只有一枚 4 元硬幣：s 由大到小更新時只有 0 推到 4；s 由小到大更新時，剛湊出的 4 又推到 8，8 再推到 12，同一枚硬幣被用了三次')
    for k, (name, can, arcs, ok) in enumerate((('s 由大到小', down, d_set, True), ('s 由小到大', up, u_set, False))):
        y = 40 + k * 140
        a = s.arr(96, y, [j if can[j] else '' for j in range(SUM + 1)], size=36, gap=6, h=36, first=0, style='dim', fs=16)
        s.label(84, y + 18, name, fs=15, anchor='end', fw=600)
        for j in range(SUM + 1):
            if can[j]:
                a[j].style('ok' if j <= x else 'bad')
        for q, (u, v) in enumerate(arcs):
            col = C.G if q == 0 else C.R
            x1, x2 = a.cx(u) + (6 if q else 0), a.cx(v) - 6 * (not ok)
            s.path(f'M{num(x1)} {y - 3} V{y - 16} H{num(x2)} V{y - 4} m-4 -7 l4 7 l4 -7', stroke=col, sw=2, cap='round', join='round')
            s.label((x1 + x2) / 2, y - 28, f'+4，第 {q + 1} 次', fs=15, fw=700, fill=col)
        note = '處理 s = 4 時，4 還沒有湊出來' if ok else '處理 s = 4 時，4 剛湊出來，又被推到 8'
        s.label(a.cx(4), y + 72, note, fs=14, fill=C.G if ok else C.R)
        s.arrow(a.cx(12) if ok else a.cx(9), y + 72, a.cx(9) if ok else a.cx(12), y + 72, stroke=C.MUTED, sw=1.8)
    return s
