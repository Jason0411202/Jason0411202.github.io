from viz import *

T = '1234567891011121314151617'
CW, PITCH = 25, 27.4


def _num_of(i):
    """第 i 個字元（從 0 起算）屬於第幾個數、是第幾位。"""
    return (i, 0) if i < 9 else ((i - 9) // 2, (i - 9) % 2)


def tape():
    s = Scene('把正整數接成一長串：前 9 個字元是 1 位數，之後每 2 個字元是一個 2 位數')
    x0, y = 20, 48
    X = lambda i: x0 + i * PITCH
    for i, ch in enumerate(T):
        st = 'idle' if i < 9 else ('soft' if _num_of(i)[0] % 2 == 0 else 'teal')
        s.cell(X(i), y, CW, 36, ch, st, fs=17, rx=4)
        s.mono(X(i) + CW / 2, y + 50, i + 1, fs=11, fill=C.MUTED)
    s.mono(X(25) + 8, y + 18, '…', fs=18, fill=C.MUTED)
    s.brace(X(0), X(8) + CW, y - 6, '1 位數，每個數 1 個字元', down=False, fs=14, color=C.INK3)
    s.brace(X(9), X(24) + CW, y - 6, '2 位數，每個數 2 個字元', down=False, fs=14, color=C.V)
    s.label(x0, y + 74, '下排是第幾個字元，從 1 開始', fs=13, fill=C.MUTED, anchor='start')
    return s


def groups():
    s = Scene('每一組的字元數與累計字元數：1 位數到 4 位數累計 38889，17 位數那組包含第 10 的 18 次方個字元')
    W17 = 134
    blocks = [(1, '9', '9', '9', 72), (2, '90', '180', '189', 86), (3, '900', '2700', '2889', 96), (4, '9000', '36000', '38889', 104),
              (None, '', '', '', 34), (16, '9·10¹⁵', '1.44·10¹⁷', '1.59·10¹⁷', 122), (17, '9·10¹⁶', '1.53·10¹⁸', '1.69·10¹⁸', W17)]
    x, y = 20, 44
    s.mono(x, y + 96, '0', fs=12, fill=C.MUTED)
    s.line(x, y + 66, x, y + 84, stroke=C.LINE2, sw=1.6)
    for d, cnt, tot, cum, w in blocks:
        if d is None:
            s.mono(x + w / 2, y + 34, '…', fs=20, fill=C.MUTED)
            x += w
            s.line(x, y + 66, x, y + 84, stroke=C.LINE2, sw=1.6)
            continue
        on = d == 17
        s.rect(x + 1.5, y, w - 3, 66, fill=C.VL if on else C.PAPER, stroke=C.V if on else C.LINE2, sw=1.6 if on else 1.2, rx=6)
        s.label(x + w / 2, y + 15, f'{d} 位數', fs=14, fw=700)
        s.mono(x + w / 2, y + 34, f'{cnt}×{d}', fs=12.5, fill=C.MUTED)
        s.mono(x + w / 2, y + 52, f'={tot}', fs=13, fill=C.V, fw=700)
        x += w
        s.line(x, y + 66, x, y + 84, stroke=C.LINE2, sw=1.6)
        s.mono(x, y + 96, cum, fs=12, fill=C.INK, fw=600)
    px = x - W17 + W17 * (1e18 - 1.59e17) / 1.53e18
    s.pointer(px, y - 4, '', up=False, color=C.O)
    s.mono(px, y - 26, 'k = 10¹⁸', fs=14, fill=C.O, fw=700)
    s.label(20, y + 120, '框內是「幾個數 × 每個數幾個字元」，下排是累計的字元數', fs=13, fill=C.MUTED, anchor='start')
    return s


def minus():
    s = Scene('2 位數那組的前 8 個字元：直接用 k 除以 2 分組會錯開，先減 1 再除以 2 才會對齊')
    cs = '10111213'
    x0, w, p = 130, 56, 62
    rows = [('字元', list(cs), [i // 2 for i in range(8)], None),
            ('k', [i + 1 for i in range(8)], None, None),
            ('k / 2', [(i + 1) // 2 for i in range(8)], [(i + 1) // 2 for i in range(8)], False),
            ('(k-1) / 2', [i // 2 for i in range(8)], [i // 2 for i in range(8)], True)]
    ys = [10, 62, 104, 156]
    for (name, vals, grp, ok), y in zip(rows, ys):
        s.label(x0 - 16, y + 18, name, fs=15, anchor='end', fw=600, mono=name[0] in 'k(')
        for i, v in enumerate(vals):
            if grp is None:
                s.mono(x0 + i * p + w / 2, y + 18, v, fs=15, fill=C.MUTED)
            else:
                s.cell(x0 + i * p, y, w, 36, v, ['soft', 'teal', 'warm', 'okfill', 'dim'][grp[i]] if ok is not None else ('idle' if grp[i] % 2 else 'black'), fs=17)
        if ok is not None:
            s.mark(x0 + 8 * p + 14, y + 18, ok, r=11)
    for i in range(1, 4):
        s.line(x0 + 2 * i * p - 3, 4, x0 + 2 * i * p - 3, 198, stroke=C.O, sw=1.8, dash='6 4')
    return s


def locate():
    s = Scene('範例的三個詢問：扣掉整組字元，再用商與餘數找出是哪個數的第幾位')
    x0, y = 20, 40
    X = lambda i: x0 + i * PITCH
    cells = [s.cell(X(i), y, CW, 36, ch, 'idle', fs=17, rx=4) for i, ch in enumerate(T)]
    idx = [s.mono(X(i) + CW / 2, y + 50, i + 1, fs=11, fill=C.MUTED) for i in range(len(T))]
    tag = s.label(X(24) + CW, y + 72, '下排：第幾個字元', fs=13, fill=C.MUTED, anchor='end')
    ptr = s.pointer(X(18) + CW / 2, y - 3, '', up=False, color=C.V)
    pt = s.mono(X(18) + CW / 2, y - 24, 'k = 19', fs=15, fill=C.V, fw=700)
    y2 = 146
    vk = s.var(20, y2, 'k', 19, w=56, namew=26)
    vd = s.var(132, y2, 'd', '', w=56, namew=26)
    vi = s.var(244, y2, 'k-1', '', w=56, namew=44, style='warm')
    vn = s.var(374, y2, 'num', '', w=62, namew=44, style='teal')
    va = s.var(510, y2, '答案', '', w=56, namew=48, style='ok')

    def point(i, k):
        ptr.move(X(i) + CW / 2)
        pt.set(text=f'k = {k}', x=X(i) + CW / 2)

    def shade(base=None, d=2, upto=None, num=None, digit=None):
        """base 是這組的起點；num 是第幾個數，digit 是第幾位。"""
        for i, c in enumerate(cells):
            if base is None:
                c.style('idle')
            elif i < base or (base == 0 and i >= 9):
                c.style('dim')
            elif num is None:
                c.style('idle')
            else:
                g = (i - base) // d
                c.style('okfill' if g == num and (i - base) % d == digit else 'teal' if g == num else 'pale' if g < num else 'idle')

    def index(base, start, text):
        for i, t in enumerate(idx):
            if i < base or (base == 0 and start == 0 and i >= 9):
                t.set(text='')
            else:
                t.set(text=i - base + start)
        tag.set(text=text)

    s.step('k = 19，要找第 19 個字元。實際的 k 可達 10^18，不可能真的接出整串數字，只能一組一組跳過。')
    vd.set(1)
    shade(9)
    s.step('先看 1 位數那組，共 9 × 1 = 9 個字元。19 大於 9，答案不在這組，整組跳過。')
    vk.set(10)
    vd.set(2)
    point(18, 10)
    index(9, 1, '下排：這組的第幾個字元')
    s.step('扣掉 9 個字元，k = 19 - 9 = 10。2 位數那組有 90 × 2 = 180 個字元，10 不超過 180，所以答案是這組的第 10 個字元。')
    vi.set(9)
    index(9, 0, '下排：減 1 之後的編號')
    s.step('把 k 減 1，改成從 0 開始編號，要找的字元編號是 9。每 2 個字元是一個數。')
    for g in range(4):
        cells[9 + 2 * g].style('pale')
        cells[10 + 2 * g].style('pale')
        s.phase(260)
    cells[17].style('teal')
    cells[18].style('teal')
    vn.set(14)
    s.step('9 / 2 = 4，代表前面有 4 個完整的數。這組從 10 開始，往後數 4 個，`num` = 10 + 4 = 14。')
    shade(9, 2, num=4, digit=1)
    va.set(4)
    assert T[18] == '4'
    s.step('9 % 2 = 1，代表 14 從左邊數來的第 1 位（最左邊算第 0 位），答案是 4。')
    for v in (vi, vn, va):
        v.set('')
    vk.set(3)
    point(11, 3)
    vi.set(2)
    vn.set(11)
    shade(9, 2, num=1, digit=0)
    va.set(1)
    assert T[11] == '1'
    s.step('k = 12：扣掉 9 之後是 3，減 1 之後的編號是 2。2 / 2 = 1，`num` = 10 + 1 = 11；2 % 2 = 0，取第 0 位，答案是 1。')
    vk.set(7)
    vd.set(1)
    point(6, 7)
    vi.set(6)
    vn.set(7)
    index(0, 0, '下排：減 1 之後的編號')
    shade(0, 1, num=6, digit=0)
    va.set(7)
    s.step('k = 7：不超過 9，不必跳過任何一組，編號是 6。6 / 1 = 6，`num` = 1 + 6 = 7；6 % 1 = 0，答案是 7。')
    return s
