from viz import *


def capacity():
    s = Scene('5 格最多放 3 個相同字母，而且第一格一定要放；4 格最多放 2 個，第一格可以不放')
    w, gap = 40, 6
    rows = [(5, [(0, 2, 4)], '放滿 3 個只有這一種放法，第一格一定要放它'),
            (4, [(0, 2), (0, 3), (1, 3)], '放滿 2 個有三種放法，第一格不一定要放它')]
    y = 12
    for m, ways, note in rows:
        s.label(20, y + 20, f'm = {m}', fs=16, fw=700, anchor='start', mono=True)
        s.label(20, y + 44, f'最多 {(m + 1) // 2} 個', fs=14, anchor='start', fill=C.MUTED)
        for k, way in enumerate(ways):
            for j in range(m):
                on = j in way
                s.cell(120 + j * (w + gap), y + k * (w + 6), w, w, 'X' if on else '', ('okfill' if j == 0 else 'ok') if on else 'idle', fs=18)
        s.label(376, y + (len(ways) * (w + 6) - 6) / 2, note, fs=15, anchor='start', fw=500)
        y += len(ways) * (w + 6) + 22
    return s


def fail():
    s = Scene('ABBBC：只放最小的字母會剩下相鄰的兩個 B；先檢查個數才能排出 BABCB')
    w, gap = 52, 10
    for k, (title, seq, ok, note) in enumerate([
            ('只放與前一格不同的最小字母', 'ABCBB', False, ['', '', '', '', '只剩 B']),
            ('先檢查有沒有必須放的字母', 'BABCB', True, ['3 > 5/2', '', '2 > 3/2', '', '1 > 1/2'])]):
        y = 14 + k * 128
        s.label(20, y, title, fs=15, fw=700, anchor='start', fill=C.G if ok else C.R)
        for j, c in enumerate(seq):
            must = bool(note[j]) and ok
            s.cell(20 + j * (w + gap), y + 18, w, 46, c, 'bad' if (not ok and j >= 3) else 'warm' if must else 'idle', fs=20)
            if note[j]:
                s.label(20 + j * (w + gap) + w / 2, y + 80, note[j], fs=13, fill=C.O if ok else C.R, mono=ok, fw=600)
        s.mark(350, y + 41, ok, r=12)
        s.label(374, y + 41, '最後兩個 B 相鄰，填不完' if not ok else '橙色是必須放的格子，其餘放最小的字母', fs=15, anchor='start', fill=C.R if not ok else C.INK)
    return s


def run():
    t = 'HATTIVATTI'
    n = len(t)
    s = Scene('HATTIVATTI 逐格填入：柱子是各字母剩下的個數，虛線是剩餘格數的一半')
    L = sorted(set(t))
    cnt = {c: t.count(c) for c in L}
    x0, w, gap, base, U = 40, 50, 30, 200, 34
    X = {c: x0 + i * (w + gap) for i, c in enumerate(L)}
    s.line(x0 - 14, base, X[L[-1]] + w + 14, base, stroke=C.LINE2, sw=2)
    bars = {c: s.rect(X[c], base - cnt[c] * U, w, cnt[c] * U, fill=C.PAPER3, stroke=C.LINE2, sw=1.5, rx=3) for c in L}
    names = {c: s.mono(X[c] + w / 2, base + 17, c, fs=18, fw=700) for c in L}
    num_ = {c: s.label(X[c] + w / 2, base + 37, f'{cnt[c]} 個', fs=13, fill=C.MUTED) for c in L}
    m = n
    yl = lambda: base - m / 2 * U
    line = s.line(x0 - 14, yl(), X[L[-1]] + w + 14, yl(), stroke=C.O, sw=2.2, dash='7 5')
    lt = s.mono(X[L[-1]] + w + 22, yl(), 'm/2 = 5', fs=15, fill=C.O, anchor='start', fw=700)
    s.label(560, 34, '剩下的格數', fs=14, fill=C.MUTED, anchor='start')
    vm = s.var(560, 48, 'm', n, w=56, namew=26, style='warm')
    vp = s.var(560, 98, 'prev', '', w=56, namew=54, style='idle')
    out = [s.cell(40 + i * 50, 258, 44, 44, '', 'ghost', fs=19) for i in range(n)]
    s.step('柱子是每個字母剩下的個數，虛線是剩餘格數 m 的一半，畫的都是放下這一格之前的數量。某根柱子超過虛線，這一格就必須放那個字母。')
    prev, ans = None, ''
    half = lambda v: f'{v / 2:g}'

    def drop_prev():
        """前一格放下之後，柱子下降 1，虛線下降 0.5。"""
        for c in L:
            bars[c].set(fill=C.PAPER3, stroke=C.LINE2)
        if prev is not None:
            bars[prev].set(y=base - cnt[prev] * U, height=cnt[prev] * U)
            num_[prev].set(text=f'{cnt[prev]} 個')
        line.set(y1=yl(), y2=yl())
        lt.set(text=f'm/2 = {half(m)}', y=yl())
        vm.set(m)
        vp.set(prev or '')
        for c in L:
            names[c].set(fill=C.FAINT if c == prev or not cnt[c] else C.INK)

    while m:
        if prev is not None:
            drop_prev()
            s.phase(560)
        over = [c for c in L if cnt[c] * 2 > m]
        assert len(over) <= 1
        pick = over[0] if over else min(c for c in L if cnt[c] and c != prev)
        assert pick != prev
        bars[pick].set(fill=C.OL if over else C.VL, stroke=C.O if over else C.V)
        s.phase(420)
        if over:
            cap = f'm = {m}：{pick} 有 {cnt[pick]} 個，超過虛線 {half(m)}，這一格必須放 {pick}。'
        else:
            low = min(c for c in L if cnt[c])
            skip = f'最小的是 {low}，但與前一格相同，' if low == prev else ''
            cap = f'm = {m}：沒有柱子超過虛線 {half(m)}。{skip}放{"下一個小的" if skip else "最小的"} {pick}。'
        fly = s.cell(X[pick] + 3, base - cnt[pick] * U, 44, 34, pick, 'warm' if over else 'soft', fs=19).hide()
        s.phase(30)
        fly.show()
        s.phase(30)
        fly.move(out[n - m].x, 263)
        ans += pick
        s.step(cap)
        cnt[pick] -= 1
        m -= 1
        prev = pick
    assert ans == 'AHATITITVT'
    drop_prev()
    line.hide()
    lt.hide()
    s.step('10 格全部填完，結果是 AHATITITVT，與範例的輸出相同。')
    return s


def drop():
    s = Scene('每放一格虛線下降 0.5、被放的柱子下降 1：高出 0.5 的柱子不放就會超過上限，放了就與虛線等高')
    U, w, base = 32, 46, 150
    panels = [('沒有超過虛線，這一格不放它', 6, 3, 5, 3, True, '高出 0.5，仍在上限內'),
              ('高出 0.5，這一格不放它', 5, 3, 4, 3, False, '高出 1，超過上限'),
              ('高出 0.5，這一格放它', 5, 3, 4, 2, True, '與虛線等高')]
    for k, (title, m1, c1, m2, c2, ok, note) in enumerate(panels):
        x0 = 20 + k * 236
        s.label(x0 + 96, 12, title, fs=14, fw=700)
        for j, (m, c) in enumerate(((m1, c1), (m2, c2))):
            x = x0 + 18 + j * 110
            last = j == 1
            over = c > m / 2
            s.rect(x, base - c * U, w, c * U, fill=(C.GL if ok else C.RL) if last else C.PAPER3, stroke=(C.G if ok else C.R) if last else C.LINE2, sw=1.6, rx=3)
            s.line(x - 12, base, x + w + 12, base, stroke=C.LINE2, sw=2)
            y = base - m / 2 * U
            s.line(x - 14, y, x + w + 14, y, stroke=C.O, sw=2.2, dash='6 4')
            s.mono(x + w / 2, base - 14, c, fs=15, fw=700)
            s.mono(x + w / 2, base + 16, f'm = {m}', fs=13, fill=C.MUTED)
        s.arrow(x0 + 82, 96, x0 + 110, 96, stroke=C.INK3)
        s.label(x0 + 96, base + 42, note, fs=14, fw=600, fill=C.G if ok else C.R)
        if k:
            s.line(x0 - 22, 4, x0 - 22, base + 48, stroke=C.LINE, dash='4 5')
    return s
