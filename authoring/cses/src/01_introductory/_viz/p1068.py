from viz import *


def _seq(n):
    out = [n]
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        out.append(n)
    return out


def _station(s, x, w, title, y=56, h=92):
    box = s.rect(x, y, w, h, fill=C.PAPER, stroke=C.LINE2, sw=1.6, rx=12)
    s.label(x + w / 2, y + 24, title, fs=16, fw=700)
    return box


def loop():
    seq = _seq(3)
    s = Scene('迴圈的三站：輸出 n、檢查 n 是否為 1、更新 n，下方是逐一產生的輸出')
    st = [_station(s, 20, 170, '① 輸出 n'), _station(s, 260, 170, '② n 是 1 嗎？'), _station(s, 500, 170, '③ 更新 n')]
    cx = [105, 345, 585]
    s.arrow(190, 102, 258, 102)
    s.arrow(430, 102, 498, 102)
    s.label(464, 86, '不是', fs=13, fill=C.MUTED)
    s.path('M585 56 V26 H105 V46', stroke=C.INK3, sw=1.6)
    s.path('M101.5 48 L105 55 L108.5 48', stroke=C.INK3, sw=1.6, cap='round', join='round')
    s.label(345, 14, '回到第一站，開始下一圈', fs=13, fill=C.MUTED)
    out_arrow = s.arrow(345, 148, 345, 184)
    s.label(362, 166, '是', fs=13, fill=C.MUTED, anchor='start')
    leave = s.pill(345, 199, '離開迴圈', style='idle', fs=14, h=28)
    rule = s.label(585, 168, '', fs=14, fill=C.O, fw=500)
    s.label(24, 258, '輸出', fs=14, fill=C.MUTED, anchor='start')
    slots = [s.cell(70 + i * 62, 234, 54, 48, '', 'ghost', fs=18) for i in range(len(seq))]
    fly = s.mono(cx[0], 124, '', fs=18, fill=C.V, fw=700, op=0)
    tok = s.g(cx[0], 124)
    tok.circle(0, 0, 20, fill=C.V, stroke=C.V)
    tv = tok.mono(0, 0, 3, fs=17, fill=C.WHITE, fw=700)

    def at(i):
        for k, b in enumerate(st):
            b.set(fill=C.VL if k == i else C.PAPER, stroke=C.V if k == i else C.LINE2)
        if i is not None:
            tok.move(cx[i])

    def output(i):
        at(0)
        slots[i].style('pale').text(seq[i])

    s.step('每一圈依序經過三站：輸出 n、檢查 n 是不是 1、更新 n。一開始 n = 3，停在第一站。')
    output(0)
    s.step('第一站：先輸出目前的 n，也就是 3。')
    at(1)
    s.step('第二站：3 不是 1，迴圈繼續，往第三站走。')
    at(2)
    rule.set('奇數：3 × 3 + 1 = 10')
    s.phase()
    tv.set(10)
    s.step('第三站：3 是奇數，n 更新成 3 × 3 + 1 = 10，然後回到第一站，開始第 2 圈。')
    for i in range(1, len(seq) - 1):
        v, nx = seq[i], seq[i + 1]
        rule.set('')
        output(i)
        s.phase(420)
        at(1)
        s.phase(420)
        at(2)
        t = f'偶數：{v} / 2 = {nx}' if v % 2 == 0 else f'奇數：{v} × 3 + 1 = {nx}'
        rule.set(t)
        tv.set(nx)
        s.step(f'第 {i + 1} 圈：輸出 {v}，{v} 不是 1，{"偶數除以 2" if v % 2 == 0 else "奇數乘 3 加 1"}，n 變成 {nx}。')
    rule.set('')
    output(len(seq) - 1)
    s.step(f'第 {len(seq)} 圈：先輸出 1。此時最後的 1 已經寫進輸出。')
    at(1)
    s.phase()
    at(None)
    out_arrow.set(stroke=C.G)
    leave.style('ok')
    tok.move(345, 124)
    tok.hide()
    for c in slots:
        c.style('ok')
    s.step(f'第二站：n 是 1，從這裡離開迴圈，不再更新。輸出共有 {len(seq)} 個數，包含最後的 1。')
    return s


def exit():
    seq = _seq(3)
    s = Scene('比較兩種迴圈寫法的輸出，先檢查再輸出的寫法會漏掉最後的 1')
    for k, (title, flow, miss) in enumerate([
            ('先輸出、再檢查：while (1) 搭配 break', ['輸出 n', 'n == 1 就 break', '更新 n'], False),
            ('先檢查、再輸出：while (n != 1)', ['n == 1 就結束', '輸出 n', '更新 n'], True)]):
        y = 16 + k * 152
        s.label(20, y, title, fs=16, fw=700, anchor='start', fill=C.R if miss else C.G)
        x = 20
        for i, t in enumerate(flow):
            chk = '==' in t
            s.cell(x, y + 20, 150, 36, t, 'soft' if chk else 'idle', fs=14, rx=8)
            if i < 2:
                s.arrow(x + 152, y + 38, x + 178, y + 38)
            x += 180
        s.label(20, y + 92, '輸出', fs=14, fill=C.MUTED, anchor='start')
        for i, v in enumerate(seq):
            last = i == len(seq) - 1
            c = s.cell(64 + i * 56, y + 72, 48, 40, '' if last and miss else v, 'okfill' if last and not miss else 'idle', fs=16)
            if last and miss:
                c.r.set(fill=C.RL, stroke=C.R, dash='5 4')
                s.label(64 + i * 56 + 58, y + 92, '1 沒有輸出', fs=14, fill=C.R, anchor='start', fw=500)
    s.line(20, 146, 660, 146, stroke=C.LINE, dash='4 5')
    return s


def overflow():
    n = 704511
    seq = _seq(n)
    LIM = 2147483647
    s = Scene('n = 704511 的數列以對數刻度畫成折線，中段超過 int 的上限')
    x0, x1, y0, y1, top = 66, 690, 250, 30, 12
    X = lambda i: x0 + i / (len(seq) - 1) * (x1 - x0)
    Y = lambda v: y0 - math.log10(v) / top * (y0 - y1)
    s.rect(x0, y1, x1 - x0, Y(LIM) - y1, fill=C.RL, stroke='none', sw=0)
    for e in range(0, top + 1, 3):
        s.line(x0, Y(10 ** e), x1, Y(10 ** e), stroke=C.PAPER3, sw=1)
        s.mono(x0 - 10, Y(10 ** e), f'10{sup(e)}', fs=13, fill=C.MUTED, anchor='end')
    s.line(x0, Y(LIM), x1, Y(LIM), stroke=C.R, sw=1.8, dash='7 5')
    s.label(x1 - 8, Y(LIM) - 14, '超過這條線，int 存不下（約 2.1·10⁹）', fs=14, fill=C.R, anchor='end', fw=500)
    d = 'M' + ' L'.join(f'{num(X(i))} {num(Y(v))}' for i, v in enumerate(seq))
    s.path(d, stroke=C.V, sw=1.8, join='round')
    p = max(range(len(seq)), key=lambda i: seq[i])
    s.circle(X(p), Y(seq[p]), 5, fill=C.R, stroke=C.WHITE, sw=1.5)
    s.label(X(p) - 10, Y(seq[p]) - 12, f'最大值 {seq[p]}', fs=14, fill=C.R, fw=700, anchor='end' if X(p) > 300 else 'start')
    s.circle(X(0), Y(n), 5, fill=C.V, stroke=C.WHITE, sw=1.5)
    s.label(X(0) + 10, Y(n) + 18, '輸入 704511', fs=14, fill=C.V, fw=500, anchor='start')
    s.circle(X(len(seq) - 1), Y(1), 5, fill=C.G, stroke=C.WHITE, sw=1.5)
    s.label(X(len(seq) - 1) + 14, Y(1) - 10, '1', fs=14, fill=C.G, fw=700)
    s.label((x0 + x1) / 2, y0 + 20, f'由左到右是數列的每一步，共 {len(seq)} 個數', fs=13, fill=C.MUTED)
    return s
