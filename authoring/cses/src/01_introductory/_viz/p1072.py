from viz import *


def _horse(g, x, y, color, r=15):
    k = g.g(x, y)
    k.circle(0, 0, r, fill=color, stroke=C.WHITE, sw=1.5)
    k.label(0, 0, '馬', fs=r, fill=C.WHITE, fw=700)
    return k


def _frame(g, x, y, rows, cols, sz, r=15):
    """rows×cols 的框，兩組對角各放一對騎士。"""
    f = g.g(x, y)
    cx = [sz / 2, cols * sz - sz / 2]
    cy = [sz / 2, rows * sz - sz / 2]
    f.rect(0, 0, cols * sz, rows * sz, fill='none', stroke=C.INK3, sw=3)
    f.line(cx[0], cy[0], cx[1], cy[1], stroke=C.V, sw=2.4)
    f.line(cx[1], cy[0], cx[0], cy[1], stroke=C.T, sw=2.4)
    for (a, b, c) in ((0, 0, C.V), (1, 1, C.V), (1, 0, C.T), (0, 1, C.T)):
        _horse(f, cx[a], cy[b], c, r)
    return f


def attack():
    s = Scene('左邊是一個騎士能攻擊的 8 格；右邊的 2×3 與 3×2 長方形各有兩組對角，每組對角都是一對互相攻擊的騎士')
    sz, x0, y0 = 38, 20, 40
    g = s.grid(x0, y0, 5, 5, sz)
    for dy, dx in ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)):
        g[2 + dy][2 + dx].style('pale')
        s.circle(x0 + (2 + dx + 0.5) * sz, y0 + (2 + dy + 0.5) * sz, 5, fill=C.V, stroke='none', sw=0)
    s.rect(x0 + 2 * sz, y0 + sz, 3 * sz, 2 * sz, fill='none', stroke=C.INK3, sw=3)
    s.line(x0 + 2.5 * sz, y0 + 2.5 * sz, x0 + 4.5 * sz, y0 + 1.5 * sz, stroke=C.V, sw=2.4)
    _horse(s, x0 + 2.5 * sz, y0 + 2.5 * sz, C.V)
    s.label(x0 + 2.5 * sz, 18, '騎士可以攻擊的 8 格', fs=15, fw=700)
    s.label(x0 + 2.5 * sz, y0 + 5 * sz + 18, '與任何一格都框成一個長方形', fs=14, fill=C.MUTED)
    s.label(330, 18, '2×3 的長方形', fs=15, fw=700)
    s.grid(258, 78, 2, 3, 48)
    _frame(s, 258, 78, 2, 3, 48)
    s.label(560, 18, '3×2 的長方形', fs=15, fw=700)
    s.grid(512, 54, 3, 2, 48)
    _frame(s, 512, 54, 3, 2, 48)
    s.label(444, y0 + 5 * sz + 18, '同色的兩個騎士互相攻擊，每個長方形有 2 對', fs=14, fill=C.MUTED)
    return s


def slide():
    k, sz, x0, y0 = 4, 56, 30, 20
    s = Scene('4×4 棋盤上依序放置 2×3 與 3×2 的框，每個位置增加 2 種互相攻擊的放法')
    g = s.grid(x0, y0, k, k, sz)
    vt = s.var(330, 24, 'total', 120, w=76, namew=78)
    va = s.var(330, 74, 'attack', 0, w=76, namew=78, style='bad')
    vr = s.var(330, 124, '答案', '', w=76, namew=78, style='ok')
    note = s.label(334, 196, '', fs=16, fw=600, anchor='start')
    f1 = _frame(s, x0, y0, 2, 3, sz).hide()
    f2 = _frame(s, x0, y0, 3, 2, sz).hide()
    s.step('4×4 的棋盤有 16 格，任選兩格放騎士，共 16 × 15 / 2 = 120 種。接下來要數其中有幾種會互相攻擊。')
    atk = 0

    def put(f, r, c):
        nonlocal atk
        f.move(x0 + c * sz, y0 + r * sz)
        g[r][c].style('pale')
        atk += 2
        va.set(atk)

    f1.show()
    put(f1, 0, 0)
    s.step('在左上角放一個 2×3 的框。框裡有紫色與青色兩組對角，所以多 2 種互相攻擊的放法。')
    put(f1, 0, 1)
    s.step('框往右移一格，兩組對角都換成新的格子，又多 2 種。再往右就超出棋盤了。')
    for r in (1, 2):
        for c in (0, 1):
            put(f1, r, c)
            s.phase(420)
    note.set('左上角：3 列 × 2 行 = 6 個位置')
    s.step('往下兩列也一樣。淺紫色是框的左上角放過的位置：前 3 列、前 2 行，共 6 個，得到 6 × 2 = 12 種。')
    for row in g:
        for c in row:
            c.style('idle')
    f1.hide()
    f2.show()
    note.set('')
    s.phase(300)
    for r in (0, 1):
        for c in (0, 1, 2):
            put(f2, r, c)
            s.phase(380)
    note.set('左上角：2 列 × 3 行 = 6 個位置')
    s.step('換成 3×2 的框。左上角可以放在前 2 列、前 3 行，也是 6 個位置，再多 12 種，合計 24 種。')
    f2.hide()
    note.set('120 - 24 = 96')
    vr.set(120 - atk)
    s.step('全部 120 種扣掉互相攻擊的 24 種，k = 4 的答案是 96。')
    return s


def bars():
    s = Scene('k = 1 到 5 的全部放法，拆成互相攻擊的與不互相攻擊的兩部分')
    x0, U, top = 74, 1.5, 40
    s.rect(x0, 8, 16, 16, fill=C.GL, stroke=C.G, sw=1.4, rx=3)
    s.label(x0 + 24, 16, '答案', fs=14, anchor='start')
    s.rect(x0 + 84, 8, 16, 16, fill=C.RL, stroke=C.R, sw=1.4, rx=3)
    s.label(x0 + 108, 16, '互相攻擊', fs=14, anchor='start')
    for i, k in enumerate(range(1, 6)):
        y = top + i * 38
        t, a = k * k * (k * k - 1) // 2, 4 * (k - 1) * (k - 2)
        s.mono(x0 - 12, y + 13, f'k = {k}', fs=15, anchor='end')
        if t:
            s.rect(x0, y, (t - a) * U, 26, fill=C.GL, stroke=C.G, sw=1.4)
        if a:
            s.rect(x0 + (t - a) * U, y, a * U, 26, fill=C.RL, stroke=C.R, sw=1.4)
        if (t - a) * U > 40:
            s.mono(x0 + (t - a) * U / 2, y + 13, t - a, fs=15, fill=C.G, fw=700)
        s.mono(x0 + t * U + 12, y + 13, f'{t} - {a} = {t - a}', fs=15, anchor='start')
    return s
