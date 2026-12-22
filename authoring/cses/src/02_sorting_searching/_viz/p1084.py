from viz import *

A, B, K = [60, 45, 80, 60], [30, 60, 75], 5
SMALL = 0.72  # 下標的字級比例


def _name(s, x, y, text, fs=16, fill=C.INK, anchor='middle', fw=700):
    """帶下標的變數，底線後的一個字母畫成下標，例如 a_i-k。"""
    runs, i = [], 0
    while i < len(text):
        if text[i] == '_':
            runs.append((text[i + 1], fs * SMALL, fs * 0.26))
            i += 2
        else:
            runs.append((text[i], fs, 0))
            i += 1
    w = sum(tw(c, f) for c, f, _ in runs)
    x -= {'middle': w / 2, 'end': w}.get(anchor, 0)
    for c, f, dy in runs:
        s.mono(x, y + dy, c, fs=f, fill=fill, anchor='start', fw=fw)
        x += tw(c, f)


def _dot(s, x, y, text='', style='idle', r=17, fs=15):
    """一間公寓：圓圈，中間寫大小。"""
    return s.cell(x - r, y - r, r * 2, r * 2, text, style, fs=fs, rx=r)


def cases():
    s = Scene('公寓與目前申請者的範圍有三種關係：公寓太小就捨棄公寓，公寓太大就捨棄申請者，落在範圍內就配對')
    W3, BAR = 216, 80
    panels = [('公寓太小', 24, (104, 178), '後面的橫條更靠右', '也碰不到紅色圓圈', '捨棄公寓'),
              ('公寓太大', 160, (198,), '剩下的圓圈更靠右', '也碰不到紅色橫條', '捨棄申請者'),
              ('公寓落在範圍內', 104, (160, 198), '圓圈的正下方', '就是橫條', '兩者配對')]
    lefts = (56, 84, 124)  # 目前與之後兩位申請者的橫條左端
    y0, h, dy = 92, 28, 36
    for p, (title, bx, later, l1, l2, act) in enumerate(panels):
        x = 14 + p * (W3 + 22)
        s.label(x + W3 / 2, 10, title, fs=16, fw=700)
        bad, ok = C.R, C.G
        for k, l in enumerate(lefts):
            st = 'dim' if k else ('soft', 'bad', 'ok')[p]
            s.cell(x + l, y0 + k * dy, BAR, h, '', st)
        _name(s, x + lefts[0] + BAR / 2, y0 + h / 2, 'a_i', fs=16, fill=(C.V, C.R, C.G)[p])
        for v in later:
            _dot(s, x + v, 48, '', 'dim', r=12)
        _dot(s, x + bx, 48, '', ('bad', 'soft', 'ok')[p], r=16)
        _name(s, x + bx, 47, 'b_j', fs=15, fill=(C.R, C.V, C.G)[p])
        end = y0 - 2 if p == 2 else y0 + h + (dy * 2 if p == 0 else 0) + 4
        s.line(x + bx, 66, x + bx, end, stroke=ok if p == 2 else bad, sw=2.2, dash=None if p == 2 else '6 4')
        s.label(x + W3 / 2, 224, l1, fs=14, fill=C.INK3)
        s.label(x + W3 / 2, 244, l2, fs=14, fill=C.INK3)
        s.label(x + W3 / 2, 272, act, fs=16, fw=700, fill=ok if p == 2 else bad)
        if p:
            s.line(x - 11, 2, x - 11, 282, stroke=C.LINE, dash='4 5')
    return s


def run():
    a, b = sorted(A), sorted(B)
    n, m = len(a), len(b)
    s = Scene('範例 k = 5：四位申請者的可接受範圍畫成橫條，三間公寓畫成圓圈，兩個指標依序比較，配成 60 與 60、80 與 75 兩對')
    yb, y0, h, dy = 40, 78, 30, 38
    ax = s.axis(118, 598, y0 + n * dy + 14, 25, 90, ticks=range(30, 91, 10), name='大小')
    s.label(4, yb, '公寓', fs=15, anchor='start', fw=500)
    s.label(4, y0 + (n * dy - 8) / 2, '申請者', fs=15, anchor='start', fw=500)
    bars, ends, dots = [], [], []
    for r, v in enumerate(a):
        bars.append(ax.bar(v - K, v + K, y0 + r * dy, v, 'idle', h=h, fs=17))
        ends.append([s.mono(ax.at(t) + d, y0 + r * dy + h / 2, t, fs=13, fill=C.MUTED, anchor=side)
                     for t, d, side in ((v - K, 6, 'start'), (v + K, -6, 'end'))])
    probe = [s.line(ax.at(v), yb + 18, ax.at(v), yb + 18, stroke=C.V, sw=2.4, dash='6 4', op=0) for v in b]
    link = [s.line(ax.at(v), yb + 17, ax.at(v), yb + 17, stroke=C.G, sw=3, op=0) for v in b]
    for v in b:
        dots.append(_dot(s, ax.at(v), yb, v, 'idle', fs=16))
    pi = s.g(100, y0 + h / 2)
    pi.path('M0 0 L-10 -6 L-10 6 Z', fill=C.V, stroke='none', sw=0)
    pi.mono(-20, 0, 'i', fs=15, fill=C.V, fw=600)
    pj = s.pointer(ax.at(b[0]), yb - 21, 'j', up=False, fs=15)
    note = s.mono(0, 0, '', fs=14, fill=C.R, fw=600, op=0)
    va = s.var(546, 60, 'ans', 0, w=44, namew=42, style='idle')
    pi.hide()
    pj.hide()

    def drop(kind, q):
        """已捨棄的公寓或申請者變成灰色。"""
        if kind == 'b':
            dots[q].style('dim')
            probe[q].set(op=0)
        else:
            bars[q].style('dim')
            for e in ends[q]:
                e.set(fill=C.FAINT)

    s.step(f'圓圈是公寓，橫條是申請者能接受的範圍，中央是期望大小，左右各延伸 k = {K}。兩邊都已由小到大排序，之後以紫色標出目前比較的一對，目標是配出最多對。')
    pairs, gone = [], None
    i = j = ans = 0
    while i < n and j < m:
        if gone:
            drop(*gone)
            gone = None
        va.set(style='idle')
        note.set(op=0)
        pi.move(y=y0 + i * dy + h / 2).show()
        pj.move(ax.at(b[j])).show()
        bars[i].style('soft')
        dots[j].style('soft')
        probe[j].set(stroke=C.V)
        lo, hi = a[i] - K, a[i] + K
        top, low = y0 + i * dy, y0 + i * dy + h
        inside = lo <= b[j] <= hi
        s.phase(450)
        probe[j].set(y2=(top - 1 if inside else low + 3), op=1)
        s.phase(520)
        who = f'申請者 {a[i]}' if a.index(a[i]) == i else f'第二位期望 {a[i]} 的申請者'
        if b[j] < lo:
            assert all(b[j] < v - K for v in a[i:])
            probe[j].set(stroke=C.R)
            dots[j].style('bad')
            note.set(text=f'{b[j]} < {lo}', x=(ax.at(b[j]) + ax.at(lo)) / 2, y=top + h / 2, op=1)
            s.step(f'公寓 {b[j]} 在 {lo} 到 {hi} 的左邊，太小了。後面的橫條都更靠右，也碰不到這個圓圈，所以捨棄公寓 {b[j]}。')
            gone = 'b', j
            j += 1
        elif b[j] > hi:
            assert all(v > hi for v in b[j:])
            probe[j].set(stroke=C.R)
            bars[i].style('bad')
            note.set(text=f'{b[j]} > {hi}', x=(ax.at(b[j]) + ax.at(hi)) / 2, y=top + h / 2, op=1)
            s.step(f'公寓 {b[j]} 在 {lo} 到 {hi} 的右邊，太大了。剩下的公寓只會更大，都碰不到這條橫條，所以捨棄{who}。')
            gone = 'a', i
            i += 1
        else:
            probe[j].set(op=0)
            link[j].set(y2=top, op=1)
            dots[j].style('ok')
            bars[i].style('ok')
            ans += 1
            va.set(ans, 'warm')
            pairs.append((a[i], b[j]))
            where = '恰好是橫條的左端，也算在範圍內' if b[j] == lo else '落在橫條裡'
            s.step(f'公寓 {b[j]} 在 {lo} 到 {hi} 之間，{where}，兩者配對，`ans` 變成 {ans}。')
            i += 1
            j += 1
    assert ans == 2 and pairs == [(60, 60), (80, 75)] and i == n and j == m
    pi.hide()
    pj.hide()
    va.set(style='ok')
    s.step('申請者與公寓都處理完。綠線連起來的兩對是期望 60 配公寓 60、期望 80 配公寓 75，答案是 2。')
    return s


# 交換論證的例子：a_i、b_j 是剩下最小的，最佳分配把兩者配給別人
KS, AI, AP, BJ, BQ = 10, 50, 55, 49, 56
near = lambda x, y: abs(x - y) <= KS
assert AI <= AP and BJ <= BQ and near(AI, BQ) and near(AP, BJ) and near(AI, BJ) and near(AP, BQ)


def swap():
    s = Scene('交換論證：最佳分配把 a_i 與 b_j 配給別人時，交換成 a_i 配 b_j，配對數不變；a_i 沒有分到時改成與 b_j 配對，配對數也不變')
    top, bot, r, w, h = 86, 190, 19, 54, 34
    for p, (title, before, after) in enumerate((
            ('兩者各配給別人', [('i', 'q'), ('p', 'j')], [('i', 'j'), ('p', 'q')]),
            ('a_i 沒有分到', [('p', 'j')], [('i', 'j')]))):
        x0 = 20 + p * 356
        if p:
            _name(s, x0 + 118, 12, 'a_i', fs=16, anchor='end')
            s.label(x0 + 122, 12, '沒有分到公寓', fs=16, fw=700, anchor='start')
            s.line(x0 - 30, 2, x0 - 30, 262, stroke=C.LINE, dash='4 5')
        else:
            s.label(x0 + 150, 12, title, fs=16, fw=700)
        for q, (edges, sub_, color) in enumerate(((before, '最佳分配', C.O), (after, '調整之後', C.G))):
            x = x0 + q * 180
            X = {'j': x + 26, 'q': x + 94, 'i': x + 26, 'p': x + 94}
            used = {k for e in edges for k in e}
            for u, v in edges:
                s.line(X[u], bot, X[v], top + r, stroke=color, sw=2.8)
            for k, val in (('j', BJ), ('q', BQ))[:2 - p]:
                _dot(s, X[k], top, val, ('ok' if q else 'soft' if k == 'j' else 'idle') if k in used else 'dim', r=r, fs=16)
                _name(s, X[k], top - r - 14, f'b_{k}', fs=16, fill=C.INK3)
            for k, val in (('i', AI), ('p', AP)):
                st = ('ok' if q else 'soft' if k == 'i' else 'idle') if k in used else ('soft' if k == 'i' else 'dim')
                s.cell(X[k] - w / 2, bot, w, h, val, st, fs=16)
                _name(s, X[k], bot + h + 15, f'a_{k}', fs=16, fill=C.INK3)
            s.label(x + 60, bot + h + 44, f'{sub_}：{len(edges)} 對', fs=14, fw=600, fill=color)
        s.arrow(x0 + 134, (top + bot) / 2 + 8, x0 + 166, (top + bot) / 2 + 8, stroke=C.INK3, sw=2)
    return s


def fit():
    s = Scene('b_q 介於 b_j 與 a_i 加 k 之間，這一段完全落在 a_p 能接受的範圍內，所以 a_p 可以改配 b_q')
    marks = [(AP - KS, 'a_p-k'), (BJ, 'b_j'), (BQ, 'b_q'), (AI + KS, 'a_i+k'), (AP + KS, 'a_p+k')]
    assert [v for v, _ in marks] == sorted(v for v, _ in marks)
    y1, y2, h, ya = 82, 132, 32, 192
    ax = s.axis(92, 640, ya, 38, 67, ticks=[v for v, _ in marks], fs=15, name='大小')
    for (v, name) in marks:
        _name(s, ax.at(v), ya + 38, name, fs=15, fill=C.INK3, fw=600)
    for y, v, name, st in ((y1, AI, 'a_i', 'plain'), (y2, AP, 'a_p', 'soft')):
        _name(s, 0, y + h / 2, name, fs=17, anchor='start')
        s.mono(26, y + h / 2, f'= {v}', fs=16, anchor='start')
        ax.bar(v - KS, v + KS, y, '', st, h=h)
    # b_q 可能的位置，整段都在 a_p 的橫條裡
    s.rect(ax.at(BJ), y2 + 4, ax.at(AI + KS) - ax.at(BJ), h - 8, fill=C.GM, stroke='none', sw=0)
    for v, y0, color in ((AP - KS, y2 + h, C.V), (AP + KS, y2 + h, C.V), (AI + KS, y1 + h, C.INK3), (BJ, 49, C.INK3)):
        s.line(ax.at(v), y0, ax.at(v), ya - 5, stroke=color, sw=1.6, dash='4 4')
    s.line(ax.at(BQ), 49, ax.at(BQ), ya - 5, stroke=C.G, sw=2.6)
    for v, name, st in ((BJ, 'b_j', 'idle'), (BQ, 'b_q', 'okfill')):
        _dot(s, ax.at(v), 32, v, st, r=18, fs=16)
        _name(s, ax.at(v), 2, name, fs=16)
    return s
