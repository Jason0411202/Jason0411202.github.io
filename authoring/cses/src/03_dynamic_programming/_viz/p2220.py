from functools import lru_cache

from viz import *

A, B = 123, 321                       # 範例
NAMES = ['百位', '十位', '個位']


def _ok(v):
    """相鄰位數是否都不相同。"""
    t = str(v)
    return all(p != q for p, q in zip(t, t[1:]))


def _count(n, prefix=''):
    """0 到 n 之間、補 0 到與 n 等長之後以 prefix 開頭的合法整數個數（直接檢查每一個數）。"""
    m = len(str(n))
    return sum(_ok(v) for v in range(n + 1) if str(v).zfill(m).startswith(prefix))


def _solve(n):
    """與 AC 程式相同的 dfs，另外回傳記錄下來的 memo。"""
    t, memo = str(n), {}

    def dfs(pos, prev, tight, started):
        if pos == len(t):
            return 1
        if not tight and started and (pos, prev) in memo:
            return memo[pos, prev]
        up = int(t[pos]) if tight else 9
        res = sum(dfs(pos + 1, d, tight and d == up, started or d != 0) for d in range(up + 1) if not (started and d == prev))
        if not tight and started:
            memo[pos, prev] = res
        return res

    return dfs(0, 0, True, False), memo


F = {n: _solve(n)[0] for n in (B, A - 1)}
assert F == {321: 273, 122: 102} and F[B] - F[A - 1] == 171 == sum(_ok(v) for v in range(A, B + 1))
assert all(_solve(n)[0] == _count(n) for n in (0, 7, 10, 99, 100, 122, 321, 999, 1000))
# 不貼著上限且已經開始時，每一位都剛好有 9 種
assert all(v == 9 ** (3 - pos) for (pos, _), v in _solve(B)[1].items())


def prefix():
    """f(321) − f(122) 剩下的就是 123 到 321。"""
    s = Scene('數線上 f(321) 計算 0 到 321 的合法整數共 273 個，f(122) 計算 0 到 122 的合法整數共 102 個，兩者相減剩下 123 到 321 的 171 個')
    x0, x1 = 0, 580
    at = lambda v: x0 + v / B * (x1 - x0)
    cut = at(A - 0.5)
    for y, a, b, text, st in ((0, 0, B, f'f({B}) = {F[B]}', 'soft'), (52, 0, A - 1, f'f({A - 1}) = {F[A - 1]}', 'warm'),
                              (104, A, B, f'{A} 到 {B}：{F[B]} − {F[A - 1]} = {F[B] - F[A - 1]}', 'okfill')):
        p, q = (0 if a == 0 else cut + 1.5), (x1 if b == B else cut - 1.5)
        s.cell(p, y, q - p, 40, text, st, 18, 6)
    s.line(cut, 46, cut, 172, stroke=C.V, sw=2, dash='6 5')
    s.line(x0 - 10, 164, x1 + 10, 164, stroke=C.LINE2, sw=2)
    for x, v, anchor in ((x0, 0, 'middle'), (cut - 8, A - 1, 'end'), (cut + 8, A, 'start'), (x1, B, 'middle')):
        s.mono(x, 184, v, fs=16, anchor=anchor, fill=C.INK3)
    return s


def _digits(s, x, y, vals, styles, w=52, h=42, gap=10, fs=18):
    return [s.cell(x + k * (w + gap), y, w, h, v, st, fs, 6) for k, (v, st) in enumerate(zip(vals, styles))]


def split():
    """不超過 321 的整數依第一個變小的位數分成四類。"""
    s = Scene('把 0 到 321 補 0 成三位數，依第一個比 321 小的位數分成四類：百位變小有 300 個，百位相同而十位變小有 20 個，個位變小有 320，完全相同有 321，合計 322 個')
    x0, top, step = 116, 24, 58
    w, gap = 58, 10
    for k, name in enumerate(NAMES):
        s.label(x0 + k * (w + gap) + w / 2, 6, name, fs=15, fill=C.MUTED)
    s.label(x0 - 16, top + 21, f'N = {B}', fs=17, anchor='end', fw=700)
    _digits(s, x0, top, str(B), ['plain'] * 3, w, gap=gap)
    rx = x0 + 3 * (w + gap) + 22
    rows = [('百位變小', ('0–2', '0–9', '0–9'), ('soft', 'ok', 'ok'), 0, 299),
            ('十位變小', ('3', '0–1', '0–9'), ('warm', 'soft', 'ok'), 300, 319),
            ('個位變小', ('3', '2', '0'), ('warm', 'warm', 'soft'), 320, 320),
            ('完全相同', ('3', '2', '1'), ('warm', 'warm', 'warm'), 321, 321)]
    total, prev = 0, -1
    n = str(B)
    for k, (name, vals, st, lo, hi) in enumerate(rows):
        y = top + 66 + k * step
        # 這一類的每個數，前 k 位都與 N 相同，第 k 位比 N 小
        assert lo == prev + 1 and all(str(v).zfill(3)[:k] == n[:k] and (k == 3 or str(v).zfill(3)[k] < n[k]) for v in range(lo, hi + 1))
        s.label(x0 - 16, y + 21, name, fs=16, anchor='end', fw=600)
        _digits(s, x0, y, vals, st, w, gap=gap)
        s.mono(rx, y + 21, f'{lo:03d} 到 {hi}' if hi > lo else str(lo), fs=17, anchor='start', fw=600)
        s.label(rx + 168, y + 21, f'{hi - lo + 1} 個', fs=17, anchor='end', fw=600)
        total, prev = total + hi - lo + 1, hi
    assert total == B + 1 and prev == B
    y = top + 66 + 4 * step
    s.line(rx - 4, y - 3, rx + 172, y - 3, stroke=C.LINE2, sw=1.6)
    s.label(rx + 168, y + 18, f'合計 {total} 個', fs=17, anchor='end', fw=700, fill=C.G)
    s.legend(x0 - 98, y + 18, [('warm', '與 N 相同'), ('soft', '第一個變小'), ('ok', '任意填')], fs=14)
    return s


def zero():
    """補在前面的 0 不是真正的位數，不檢查相鄰。"""
    s = Scene('四個補 0 成三位數的例子：000 是整數 0，007 是整數 7，070 是整數 70，補在前面的灰色 0 不檢查相鄰所以都合法；300 的兩個 0 是真正的位數，相鄰且相同，不合法')
    w, gap, dx = 38, 5, 152
    for k, v in enumerate((0, 7, 70, 300)):
        t = str(v).zfill(3)
        pad = 3 - len(str(v))
        good = _ok(v)
        assert good == (v != 300)
        x = k * dx
        cells = _digits(s, x, 0, t, ['dim' if q < pad else 'plain' for q in range(3)], w, 44, gap, 19)
        if not good:
            for c in cells[1:]:
                c.style('bad')
        mid = cells[1].cx
        s.label(mid, 66, f'整數 {v}', fs=16, fw=600)
        s.mark(mid - 24, 92, good)
        s.label(mid - 8, 92, '合法' if good else '不合法', fs=15, fw=600, fill=C.G if good else C.R, anchor='start')
    return s


def run():
    """N = 321 逐位決定：下方是這一位可以填的數字，右側記錄每一種開頭的個數。"""
    s = Scene('計算 0 到 321 之間相鄰位數都不相同的整數：由百位往個位逐位決定可以填的數字，0 開頭 91 個、1 開頭 81 個、2 開頭 81 個、30 開頭 9 個、31 開頭 9 個、32 開頭 2 個，合計 273 個')
    x0, w, gap = 62, 54, 10
    for k, name in enumerate(NAMES):
        s.label(x0 + k * (w + gap) + w / 2, 0, name, fs=14, fill=C.MUTED)
    s.label(x0 - 14, 37, '上限 N', fs=15, anchor='end', fw=600)
    s.label(x0 - 14, 93, '填寫', fs=15, anchor='end', fw=600)
    lim = _digits(s, x0, 16, str(B), ['plain'] * 3, w, 42, gap, 19)
    slot = _digits(s, x0, 72, [''] * 3, ['ghost'] * 3, w, 42, gap, 19)
    expr = s.label(x0, 152, '', fs=18, fw=700, fill=C.INK, anchor='start')

    # 下方：這一位的十個數字
    cy = 226
    title = s.label(0, cy - 20, '', fs=15, fw=600, fill=C.V, anchor='start')
    many = s.label(10 * 53 - 9, cy - 20, '', fs=16, fw=700, fill=C.G, anchor='end')
    chips = s.cells(0, cy, range(10), size=44, gap=9, style='dim', fs=18, h=42)
    cross = [s.mark(c.x + 42, cy + 2, False, 8).hide() for c in chips]
    key = s.g(0, 0, op=1)
    key.legend(0, cy + 66, [('ok', '可以填'), ('dim', '超過上限'), ('bad', '與前一位相同')], fs=14)

    # 右側：每一種開頭的個數
    lx, cw = 352, 28
    s.label(lx, 0, '開頭', fs=14, fill=C.MUTED, anchor='start')
    s.label(lx + 178, 0, '個數', fs=14, fill=C.MUTED, anchor='end')
    heads = ['0', '1', '2', '30', '31', '32']
    got = {}

    def record(head, n):
        """右側寫上一種開頭的個數。"""
        assert _count(B, head) == n
        k = heads.index(head)
        y = 14 + k * 28
        for q in range(3):
            if q >= len(head):
                st = 'ghost'
            elif head[:q + 1] == str(B)[:q + 1]:
                st = 'warm'
            else:
                st = 'soft'
            s.cell(lx + q * (cw + 4), y, cw, 23, head[q] if q < len(head) else '', st, 14, 4)
        s.mono(lx + 178, y + 12, n, fs=17, fw=700, anchor='end')
        got[head] = n

    def options(k, prev=None, up=9, skip=()):
        """第 k 位可以填的數字：超過 up 是灰色，與 prev 相同是紅色。回傳可以填的個數。"""
        n = 0
        title.set(text=f'{NAMES[k]}的選擇')
        for d, c in enumerate(chips):
            same = prev is not None and d == prev and d <= up
            c.style('dim' if d > up else 'bad' if same else 'ghost' if d in skip else 'ok')
            if same:
                cross[d].show()
            else:
                cross[d].hide()
            n += d <= up and not same and d not in skip
        many.set(text=f'{n} 種')
        return n

    def put(k, d, style, hold=520):
        """把數字 d 從下方移到第 k 位。"""
        f = s.cell(chips[d].x, cy, 44, 42, d, 'on', 19).hide()
        chips[d].style('on')
        s.phase(420)
        f.show()
        s.phase(20)
        f.move(slot[k].x + 5, slot[k].y)
        s.phase(hold)
        slot[k].text(d).style(style)
        f.hide()

    def reset():
        for c in slot:
            c.text('').style('ghost')
        for c in lim:
            c.style('plain')
        expr.set(text='', fill=C.INK)

    slot[0].text('?').style('on')
    lim[0].style('warm')
    assert options(0, up=int(str(B)[0])) == 4
    s.step('上排是上限 321，由百位往個位逐位填數字，不滿三位數的在前面補 0。百位最多填到橙色的 3，填 4 以上就會超過 321，所以有 0、1、2、3 四種。')

    # 1 開頭
    put(0, 1, 'soft')
    for c in lim:
        c.style('dim')
    slot[1].text('?').style('on')
    assert options(1, prev=1) == 9
    s.step('先看百位填 1。1 比 3 小，不論後面填什麼都不會超過 321，所以上限變成灰色，不再有作用。十位只要與前一位的 1 不同，有 9 種。')
    put(1, 5, 'plain')
    slot[2].text('?').style('on')
    assert options(2, prev=5) == 9
    s.phase(500)
    expr.set(text='9 × 9 = 81 個')
    record('1', 81)
    s.step('例如十位填 5，個位不能是 5，剩下 9 種。十位換成其他數字也一樣，個位都剛好少一種。所以 1 開頭有 9 × 9 = 81 個。')

    # 2 開頭
    reset()
    options(0, up=3)
    s.phase(500)
    put(0, 2, 'soft')
    for c in lim:
        c.style('dim')
    slot[1].text('?').style('on')
    assert options(1, prev=2) == 9
    s.phase(500)
    expr.set(text='9 × 9 = 81 個')
    record('2', 81)
    s.step('百位填 2 也比 3 小，算法相同。十位不能是 2，有 9 種；個位不能與十位相同，也有 9 種。2 開頭有 81 個。')

    # 0 開頭
    reset()
    options(0, up=3)
    s.phase(500)
    put(0, 0, 'dim')
    for c in lim:
        c.style('dim')
    s.phase(300)
    options(1)
    put(1, 0, 'dim')
    slot[2].text('?').style('on')
    assert options(2) == 10 == sum(_ok(v) for v in range(10))
    s.phase(400)
    expr.set(text='0 到 9：10 個')
    s.step('百位填 0，再看十位也填 0。兩個灰色的 0 都是補上的，不是真正的位數，所以個位不受限制，0 到 9 都可以填，有 10 個。')
    slot[1].text('?').style('on')
    slot[2].text('').style('ghost')
    assert options(1, skip=(0,)) == 9 and sum(_ok(v) for v in range(10, 100)) == 81
    s.phase(500)
    expr.set(text='10 + 9 × 9 = 91 個')
    record('0', 91)
    s.step('十位填 0 的情況已經在上一步算過，選項標成白色。接著看十位填 1 到 9，也就是 10 到 99。十位有 9 種，個位與十位不同也有 9 種，共 81 個。加上前一步的 10 個，0 開頭有 91 個。')

    # 3 開頭
    reset()
    options(0, up=3)
    s.phase(500)
    put(0, 3, 'warm')
    lim[0].style('warm')
    lim[1].style('warm')
    slot[1].text('?').style('on')
    assert options(1, prev=3, up=2) == 3
    s.step('百位填 3，與上限相同，標成橙色，十位仍然受上限限制。上限的十位是 2，所以十位最多填到 2，有 0、1、2 三種，接著分別計算。')
    for d in (0, 1):
        if d:
            slot[1].text('?').style('on')
            slot[2].text('').style('ghost')
            expr.set(text='')
            lim[1].style('warm')
            lim[2].style('plain')
            options(1, prev=3, up=2)
            s.phase(500)
        put(1, d, 'soft')
        lim[1].style('dim')
        lim[2].style('dim')
        slot[2].text('?').style('on')
        assert options(2, prev=d) == 9
        s.phase(400)
        expr.set(text='9 個')
        record(f'3{d}', 9)
        s.step('十位填 0，比 2 小，個位不再受上限限制。個位只要與前一位的 0 不同，30 開頭有 9 個。' if d == 0 else
               '十位填 1，也比 2 小。個位不能是 1，31 開頭有 9 個。')
    slot[1].text('?').style('on')
    slot[2].text('').style('ghost')
    expr.set(text='')
    lim[1].style('warm')
    lim[2].style('plain')
    options(1, prev=3, up=2)
    s.phase(500)
    put(1, 2, 'warm')
    lim[2].style('warm')
    slot[2].text('?').style('on')
    assert options(2, prev=2, up=1) == 2
    s.phase(400)
    expr.set(text='320、321：2 個')
    record('32', 2)
    s.step('十位填 2，前兩位都與上限相同，個位最多只能填到 1。0 與 1 都和前一位的 2 不同，所以有 320 與 321 這 2 個。')

    total = sum(got.values())
    assert total == F[B] and sorted(got) == sorted(heads)
    for c in slot:
        c.text('').style('ghost')
    for c in lim:
        c.style('plain')
    for c in (*chips, *cross, key):
        c.hide()
    title.set(text='')
    many.set(text='')
    y = 14 + len(heads) * 28 + 4
    s.line(lx, y, lx + 178, y, stroke=C.LINE2, sw=1.6)
    s.mono(lx + 178, y + 16, total, fs=19, fw=700, anchor='end', fill=C.G)
    s.label(lx, y + 16, '合計', fs=16, fw=700, fill=C.G, anchor='start')
    expr.set(text=f'f({B}) = {total}', fill=C.G)
    s.label((10 * 53 - 9) / 2, cy + 21, ' + '.join(str(got[h]) for h in heads) + f' = {total}', fs=20, fw=700, fill=C.G)
    s.step('六種開頭互不重複，也沒有遺漏。全部相加，91 + 81 + 81 + 9 + 9 + 2 = 273，所以 f(321) = 273。')
    return s


def low():
    """N = 122 的分支，合計 102。"""
    n = A - 1
    s = Scene('以同樣的方法計算 f(122)：0 開頭 91 個，10 開頭 9 個，11 開頭的前兩位相同所以 0 個，12 開頭只有 120 與 121 共 2 個，合計 102 個')
    x0, w, gap, top, step = 84, 50, 9, 24, 54
    for k, name in enumerate(NAMES):
        s.label(x0 + k * (w + gap) + w / 2, 6, name, fs=15, fill=C.MUTED)
    s.label(x0 - 14, top + 20, f'N = {n}', fs=17, anchor='end', fw=700)
    _digits(s, x0, top, str(n), ['plain'] * 3, w, 40, gap)
    tx = x0 + 3 * (w + gap) + 14
    rows = [('0', '', ('soft', 'ok', 'ok'), '與 N = 321 的 0 開頭相同'),
            ('10', '', ('warm', 'soft', 'ok'), '個位不能是 0'),
            ('11', '', ('warm', 'bad', 'ghost'), '前兩位相同，不合法'),
            ('12', '0–1', ('warm', 'warm', 'ok'), '120 與 121，122 的後兩位相同')]
    total = 0
    for k, (head, last, st, note) in enumerate(rows):
        y = top + 60 + k * step
        cnt = _count(n, head)
        total += cnt
        vals = list(head) + [''] * (3 - len(head))
        vals[2] = last
        c = _digits(s, x0, y, vals, st, w, 40, gap)
        if head == '11':
            c[0].style('bad')
        s.label(tx, y + 20, note, fs=16, anchor='start', fill=C.INK3)
        s.label(tx + 330, y + 20, f'{cnt} 個', fs=17, fw=700, anchor='end', fill=C.R if cnt == 0 else C.INK)
    assert [_count(n, r[0]) for r in rows] == [91, 9, 0, 2] and total == F[n] == 102
    y = top + 60 + 4 * step
    s.line(tx + 200, y - 4, tx + 334, y - 4, stroke=C.LINE2, sw=1.6)
    s.label(tx + 330, y + 17, f'合計 {total} 個', fs=17, fw=700, anchor='end', fill=C.G)
    return s


def memo():
    """前面填的數字不同，之後的選擇相同，只需要計算一次。"""
    val = _solve(B)[1][2, 4]
    assert val == 9 and all(_count(B, p + '4') == 9 for p in '012') and _count(B, '32') == 2 and _count(B, '00') == 10
    s = Scene('百位填 0、1、2 且十位都填 4 時，個位的選擇完全相同，都是除了 4 以外的 9 種，只計算一次並存進 memo[2][4]；貼著上限的 32 與尚未開始的 00 各只出現一次，不需要記錄')
    x0, w, gap, step = 0, 46, 8, 52
    bx = 3 * (w + gap) + 74
    for k, p in enumerate('012'):
        y = k * step
        _digits(s, x0, y, (p, '4', '?'), ('dim' if p == '0' else 'plain', 'soft', 'on'), w, 38, gap)
        s.arrow(x0 + 3 * (w + gap) + 4, y + 19, bx - 10, step + 19 + (k - 1) * 12, stroke=C.V, sw=2)
    s.cell(bx, step - 24, 330, 86, '', 'pale', 16, 8)
    s.mono(bx + 18, step + 3, f'memo[2][4] = {val}', fs=18, fw=700, anchor='start', fill=C.V)
    s.label(bx + 18, step + 35, '個位可以填 4 以外的 9 個數字', fs=16, anchor='start')
    y = 3 * step + 50
    s.line(0, y - 42, bx + 330, y - 42, stroke=C.LINE2, sw=1.4, dash='5 5')
    s.label(0, y - 16, '以下兩種開頭各只出現一次，不需要記錄', fs=15, fill=C.MUTED, anchor='start')
    for k, (vals, st, note, cnt) in enumerate(((('3', '2', '?'), ('warm', 'warm', 'on'), '前面都與 321 相同，個位最多填到 1', 2),
                                               (('0', '0', '?'), ('dim', 'dim', 'on'), '還沒有開始，個位可以填 0 到 9', 10))):
        yy = y + 6 + k * step
        _digits(s, x0, yy, vals, st, w, 38, gap)
        s.label(bx - 56, yy + 19, note, fs=16, anchor='start')
        s.label(bx + 330, yy + 19, f'{cnt} 種', fs=16, fw=600, anchor='end')
    return s
