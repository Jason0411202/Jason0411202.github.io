from viz import *

STAY = [(5, 8), (2, 4), (3, 9)]
EVENTS = sorted([(a, 1, i) for i, (a, b) in enumerate(STAY)] + [(b, -1, i) for i, (a, b) in enumerate(STAY)])


def events():
    s = Scene('三位顧客的停留區間各自拆成抵達加一、離開減一兩個事件，投影到時間軸上共有 6 個事件；相鄰兩個事件之間人數不變')
    ax = s.axis(120, 624, 168, 1, 10, name='時間')
    for i, (a, b) in enumerate(STAY):
        y = 12 + i * 46
        s.label(24, y + 15, f'第 {i + 1} 位', fs=15, anchor='start')
        for t in (a, b):
            s.line(ax.at(t), y + 15, ax.at(t), 164, stroke=C.LINE2, dash='3 5')
        ax.bar(a, b, y + 3, '', 'plain', h=24, rx=0)
        for t, txt, st in ((a, '+1', 'okfill'), (b, '−1', 'warmfill')):
            s.pill(ax.at(t), y + 15, txt, st, fs=14, w=34, h=26, mono=True)
    for t, d, _ in EVENTS:
        ax.dot(t, color=C.G if d > 0 else C.O, r=7)
    for (p, _, _), (q, _, _) in zip(EVENTS, EVENTS[1:]):
        s.brace(ax.at(p) + 6, ax.at(q) - 6, 198, '不變', color=C.INK3, fs=14)
    s.label(24, 218, '人數', fs=15, anchor='start')
    return s


def sweep():
    s = Scene('時間由早到晚掃過 6 個事件：抵達時人數加一，離開時減一，掃描過程中的最大值是 2')
    ax = s.axis(92, 560, 142, 1, 10, name='時間')
    bars, dots = [], {}
    for i, (a, b) in enumerate(STAY):
        y = 8 + i * 42
        s.label(4, y + 14, f'第 {i + 1} 位', fs=15, anchor='start')
        bars.append(ax.bar(a, b, y, '', 'idle', rx=0))
        for t, color in ((a, C.G), (b, C.O)):
            dots[t] = ax.dot(t, y + 14, color, r=7)
    base, U = 296, 44
    for k in range(3):
        s.line(ax.x0 - 12, base - k * U, ax.x1 + 12, base - k * U, stroke=C.LINE2 if k == 0 else C.PAPER3, sw=2 if k == 0 else 1.2)
        s.mono(ax.x0 - 24, base - k * U, k, fs=15, fill=C.MUTED)
    s.label(4, base - U, '人數', fs=15, anchor='start')
    # 相鄰兩個事件之間的人數，寬度隨掃描線伸長
    area = [s.rect(ax.at(t), base, 0, 0, fill=C.VL, stroke='none', sw=0) for t, _, _ in EVENTS]
    # 掃描線在刻度的位置斷開，改以圓圈標出目前的時刻
    line = s.g(ax.at(1), 0)
    line.line(0, 0, 0, ax.y + 4, stroke=C.V, sw=2.6)
    line.line(0, ax.y + 30, 0, base, stroke=C.V, sw=2.6)
    line.circle(0, ax.y + 17, 12, fill=C.V, stroke=C.V)
    now = line.mono(0, ax.y + 17, 1, fs=14, fill=C.WHITE, fw=700)
    cnt = s.var(588, 200, 'counter', 0, w=44, namew=74)
    top = s.var(588, 246, 'Max', 0, w=44, namew=74, style='idle')
    s.step('橫條是每位顧客停留的時間，綠點是抵達，橙點是離開。紫線是目前的時刻，由左往右掃；下方記錄餐廳內的人數。')
    counter = best = 0
    for k, (t, d, i) in enumerate(EVENTS):
        top.set(style='idle')
        line.move(ax.at(t))
        now.set(text=t)
        if k:
            area[k - 1].set(width=ax.at(t) - ax.at(EVENTS[k - 1][0]))
        s.phase(620)
        dots[t].set(r=11)
        s.phase(260)
        dots[t].set(r=7)
        bars[i].style('soft' if d > 0 else 'dim')
        old = counter
        counter += d
        cnt.set(counter)
        area[k].set(y=base - counter * U, height=counter * U)
        cap = f'時刻 {t}：第 {i + 1} 位顧客{"抵達" if d > 0 else "離開"}，人數由 {old} 變成 {counter}。'
        if counter > best:
            best = counter
            top.set(best, 'warm')
            cap += f'這是目前最多的人數，`Max` 更新為 {best}。'
        elif counter == best:
            cap += f'與 `Max` 相同，不必更新。'
        s.step(cap)
    assert best == 2 and counter == 0
    line.hide()
    top.set(style='ok')
    c = 0
    for k, (t, d, _) in enumerate(EVENTS):
        c += d
        if c == best:
            area[k].set(fill=C.GL)
    s.step('6 個事件處理完畢。人數最多的是綠色的兩段，時刻 3 到 4 與 5 到 8，都是 2 人，所以答案是 2。')
    return s
