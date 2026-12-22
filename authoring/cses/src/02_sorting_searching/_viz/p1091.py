from bisect import bisect_right

from viz import *

H, T = [5, 3, 7, 8, 5], [4, 8, 3]


def run():
    s = Scene('範例的票價 3 5 5 7 8：三位顧客出價 4、8、3，每次取分界線左邊最後一張票，依序買到 3、8，最後一位買不到')
    w, h, gap, x0, y0 = 54, 48, 16, 92, 66
    pos = lambda k: x0 + k * (w + gap)
    s.mono(x0 - 20, y0 + h / 2, 'tickets', fs=15, fill=C.MUTED, anchor='end')
    # 每位顧客一張卡片：左邊是出價，右邊是買到的票。先畫卡片，票移過來時才不會被蓋住
    cx, cy = lambda k: 22 + k * 172, 206
    cards, out = [], []
    for k, t in enumerate(T):
        s.label(cx(k), cy - 13, f'第 {k + 1} 位顧客', fs=14, fill=C.MUTED, anchor='start')
        r = s.rect(cx(k), cy, 158, 64, fill=C.WHITE, stroke=C.LINE, sw=1.4, rx=10)
        s.label(cx(k) + 14, cy + 32, f'出價 {t}', fs=17, fw=700, anchor='start')
        s.arrow(cx(k) + 72, cy + 32, cx(k) + 88, cy + 32, stroke=C.MUTED)
        out.append(s.cell(cx(k) + 96, cy + 8, w, h, '', 'ghost', fs=20))
        cards.append(r)
    row = [s.cell(pos(k), y0, w, h, v, 'plain', fs=20) for k, v in enumerate(sorted(H))]
    end = s.cell(pos(len(H)), y0, w, h, 'end()', 'ghost', fs=14)
    end.r.set(dash='5 4')
    cut = s.g(pos(0) - gap / 2, 0, op=0)
    cut.line(0, 6, 0, y0 + h + 12, stroke=C.O, sw=2.4, dash='6 4')
    left = cut.label(-9, 12, '', fs=14, fill=C.T, anchor='end', fw=600)
    right = cut.label(9, 12, '', fs=14, fill=C.INK3, anchor='start', fw=600)
    ub = s.pointer(pos(0) + w / 2, y0 + h + 7, 'upper_bound(4)', color=C.O, fs=14).hide()
    it = s.pointer(pos(0) + w / 2, y0 - 5, 'it', up=False, fs=15).hide()
    s.step('上排是還沒賣出的票，由小到大排列，虛線格 `end()` 是結尾，沒有票。每位顧客要買的，是不超過出價的票中最貴的一張。')
    ans = []
    for k, t in enumerate(T):
        cards[k].set(stroke=C.V, sw=2.6)
        p = bisect_right([int(c.t.text) for c in row], t)
        assert all(int(c.t.text) <= t for c in row[:p]) and all(int(c.t.text) > t for c in row[p:])
        s.phase(380)
        left.set(text=f'不超過 {t}')
        right.set(text=f'比 {t} 貴' if p < len(row) else '')
        cut.move(pos(p) - gap / 2)
        for i, c in enumerate(row):
            c.style('teal' if i < p else 'plain')
        s.phase(30)
        cut.show()
        s.phase(520)
        ub.t.set(text=f'upper_bound({t})')
        ub.move(pos(p) + w / 2)
        s.phase(30)
        ub.show()
        if p == len(row):
            s.step(f'第 {k + 1} 位出價 {t}。所有的票都不超過 {t}，橙色虛線在最右邊，`upper_bound({t})` 指向結尾 `end()`。')
        elif p == 0:
            s.step(f'第 {k + 1} 位出價 {t}。剩下的票都比 {t} 貴，橙色虛線在最左邊，`upper_bound({t})` 指向第一張票，也就是 `begin()`。')
        else:
            s.step(f'第 {k + 1} 位出價 {t}。橙色虛線左邊的票不超過 {t}，右邊的都比 {t} 貴。`upper_bound({t})` 指向虛線右邊的第一張票。')
        if p == 0:
            ans.append(-1)
            out[k].style('bad').text(-1)
            s.step('`begin()` 的左邊沒有票，不能再往前移一格。這位顧客買不到票，輸出 -1。')
        else:
            v = int(row[p - 1].t.text)
            it.move(pos(p) + w / 2)
            s.phase(30)
            it.show()
            s.phase(260)
            it.move(pos(p - 1) + w / 2)
            row[p - 1].style('okfill')
            s.step(f'`it` 往前移一格，指向虛線左邊的最後一張票。這張票是不超過 {t} 的票中最貴的一張，價格是 {v}。')
            ans.append(v)
            it.hide()
            ub.hide()
            cut.hide()
            c = row.pop(p - 1)
            s.phase(260)
            c.move(cx(k) + 96, cy + 8)
            s.phase(620)
            c.style('ok')
            for i, q in enumerate(row):
                q.move(pos(i)).style('plain')
            end.move(pos(len(row)))
            s.step(f'輸出 {v}，並以 `erase(it)` 刪除這張票。' + ('這張 3 已經賣出，之後的顧客不能再買。' if k == 0 else '剩下 5、5、7 三張票。'))
            assert k == 0 or [c.t.text for c in row] == ['5', '5', '7']
        cards[k].set(stroke=C.LINE, sw=1.4)
        ub.hide()
        cut.hide()
    assert ans == [3, 8, -1]
    for c in row:
        c.style('plain')
    s.step('三位顧客都處理完，依序輸出 3、8、-1，與範例的輸出相同。')
    return s


def erase():
    s = Scene('剩下 5 5 7 8 而顧客出價 6 時，it 指向第二張 5：erase(it) 只刪除這一張，erase(*it) 會把兩張 5 都刪除')
    row, t = [5, 5, 7, 8], 6
    p = bisect_right(row, t) - 1
    size, gap = 46, 10
    for q, (code, gone, ok, note) in enumerate((('erase(it)', [p], True, '只刪除 it 指向的那一張'),
                                                ('erase(*it)', [i for i, v in enumerate(row) if v == row[p]], False, '價格是 5 的票全部被刪除'))):
        x = 24 + q * 296
        s.mono(x, 12, code, fs=18, fw=700, anchor='start', fill=C.G if ok else C.R)
        a = s.arr(x, 66, row, size=size, gap=gap, first=0, index=False, style='plain', fs=19)
        for i in gone:
            a[i].style('bad')
        a.pointer(p, 'it', up=False)
        s.arrow(x + 107, 122, x + 107, 146, stroke=C.INK3, sw=2)
        s.arr(x, 156, [v for i, v in enumerate(row) if i not in gone], size=size, gap=gap, first=0, index=False, style='plain', fs=19)
        s.mark(x + 10, 228, ok, r=10)
        s.label(x + 27, 228, note, fs=15, anchor='start', fw=600, fill=C.G if ok else C.R)
        if q:
            s.line(x - 36, 0, x - 36, 236, stroke=C.LINE, dash='4 5')
    return s
