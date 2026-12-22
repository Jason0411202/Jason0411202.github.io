from viz import *

N, A = 20, [2, 5]


def _dfs(n, a):
    """依程式的順序列出每次判斷：(已選質數, 乘積, 結果)，結果是 ok 或 break；沒有列出的組合從未產生。"""
    out = []

    def go(i, prod, chosen):
        for j in range(i, len(a)):
            if prod > n // a[j]:
                assert prod * a[j] > n
                out.append((chosen + (a[j],), prod * a[j], 'break'))
                break
            out.append((chosen + (a[j],), prod * a[j], 'ok'))
            go(j + 1, prod * a[j], chosen + (a[j],))

    go(0, 1, ())
    return out


def run():
    s = Scene('1 到 20 每個數被計算的次數：2 的倍數各加 1，10 的倍數各減 1，5 的倍數各加 1，最後 12 個符合條件的數都恰好是 1 次')
    pos = {(): (236, 20), (2,): (176, 88), (2, 5): (176, 156), (5,): (316, 88)}
    g = s.graph(pos, [((), (2,), '×2'), ((2,), (2, 5), '×5'), ((), (5,), '×5')], r=20, fs=17,
                names={(): 1, (2,): 2, (2, 5): 10, (5,): 5})
    for v in ((2,), (2, 5), (5,)):
        g[v].style('ghost')
    s.label(20, 20, '還沒選質數', fs=14, fill=C.MUTED, anchor='start')
    s.label(20, 88, '選 1 個，用加', fs=14, fill=C.MUTED, anchor='start')
    s.label(20, 156, '選 2 個，用減', fs=14, fill=C.MUTED, anchor='start')
    tag = {v: g.tag(v, '', 'right', fs=17, color=C.V) for v in ((2,), (2, 5), (5,))}
    va = s.var(430, 70, 'ans', 0, w=64, h=38, fs=17, namew=44, style='idle')
    ex = s.mono(506, 128, '', fs=16, fill=C.INK3, fw=600)
    good = [v for v in range(1, N + 1) if any(v % p == 0 for p in A)]
    w, gap, y0 = 48, 6, 200
    num_, cnt = {}, {}
    for v in range(1, N + 1):
        r, c = divmod(v - 1, 10)
        x, y = 20 + c * (w + gap), y0 + r * 78
        num_[v] = s.cell(x, y, w, 38, v, 'plain' if v in good else 'dim', fs=18)
        cnt[v] = s.cell(x + 9, y + 41, 30, 22, 0, 'ghost', fs=14, rx=11)
    times = {v: 0 for v in num_}

    def paint(hot=()):
        for v in num_:
            num_[v].style('soft' if v in hot else 'plain' if v in good else 'dim')
            cnt[v].text(times[v]).style('ok' if times[v] == 1 else 'warm' if times[v] > 1 else 'ghost')

    s.step('下方是 1 到 20，每格底下的小數字是被計算的次數。白色的 12 個數是 2 或 5 的倍數，目標是讓這 12 個數都恰好算 1 次。')
    ans, terms, last = 0, [], None
    caps = {(2,): '選 2，乘積是 2。2 的倍數有 20 / 2 = 10 個，次數各加 1。',
            (2, 5): '往下再選 5，乘積是 10。10 與 20 是 2 與 5 共同的倍數，選 2 時加過，選 5 時還會再加，所以這裡先減 1。',
            (5,): '回到上一層，改成只選 5。5 的倍數有 20 / 5 = 4 個，次數各加 1，10 與 20 又回到 1。'}
    for chosen, prod, res in _dfs(N, A):
        assert res == 'ok'
        sign = 1 if len(chosen) % 2 else -1
        q = N // prod
        if last is not None:
            g[last].style('pale')
            tag[last].set(fill=C.MUTED)
        g.edge(chosen[:-1], chosen).style('on')
        g[chosen].style('on')
        hot = [v for v in num_ if v % prod == 0]
        assert len(hot) == q
        for v in num_:
            num_[v].style('soft' if v in hot else 'plain' if v in good else 'dim')
        s.phase(520)
        for v in hot:
            cnt[v].text('+1' if sign > 0 else '−1').style('warm')
        s.phase(620)
        for v in hot:
            times[v] += sign
        ans += sign * q
        terms.append(('+' if sign > 0 else '−') + str(q))
        paint(hot)
        tag[chosen].set(text=terms[-1])
        va.set(ans, 'soft')
        ex.set(text=' '.join(terms))
        assert ans == sum(times.values())
        s.step(caps[chosen])
        g.edge(chosen[:-1], chosen).style('idle')
        last = chosen
    assert ans == 12 == len(good) and all(times[v] == (v in good) for v in num_)
    g[last].style('pale')
    tag[last].set(fill=C.MUTED)
    for v in good:
        num_[v].style('ok')
    va.set(style='ok')
    s.step('12 個數的次數都是 1，灰色的數都是 0，沒有遺漏也沒有重複。`ans` = 10 − 2 + 4 = 12，與範例的輸出相同。')
    return s


def tree():
    n, a = 12, [2, 3, 5, 7]
    log = {c: (p, r) for c, p, r in _dfs(n, a)}
    nodes = {(): 1}

    def add(i, chosen, prod):
        for j in range(i, len(a)):
            nodes[chosen + (a[j],)] = prod * a[j]
            add(j + 1, chosen + (a[j],), prod * a[j])

    add(0, (), 1)
    ok = [c for c in log if log[c][1] == 'ok']
    cut = [c for c in log if log[c][1] == 'break']
    skip = [c for c in nodes if c and c not in log]
    assert (len(ok), len(cut), len(skip)) == (6, 5, 4)
    assert all(nodes[c] > n for c in cut + skip) and all(nodes[c] <= n for c in ok)
    s = Scene('質數 2、3、5、7 與 n = 12 的組合樹：6 種組合的乘積不超過 12，5 種在判斷時發現超過，其餘 4 種從未產生')
    leaves = [c for c in nodes if c and not any(d[:-1] == c for d in nodes if d)]
    order = sorted(leaves, key=lambda c: [a.index(p) for p in c] + [9] * (4 - len(c)))
    step, lv = 88, 74
    pos = {c: (44 + k * step, 0) for k, c in enumerate(order)}

    def place(c):
        kids = [d for d in nodes if d and d[:-1] == c]
        if kids:
            xs = [place(d) for d in kids]
            pos[c] = ((xs[0] + xs[-1]) / 2, 0)
        pos[c] = (pos[c][0], 24 + len(c) * lv)
        return pos[c][0]

    place(())
    for c in nodes:
        if c:
            st = 'ok' if c in ok else 'bad' if c in cut else 'dim'
            Edge(s, pos[c[:-1]], pos[c], 17, False, 0, f'×{c[-1]}', st, 14, 0)
    for c, p in nodes.items():
        x, y = pos[c]
        st = 'plain' if not c else 'ok' if c in ok else 'badfill' if c in cut else 'dim'
        s.cell(x - 23, y - 17, 46, 34, p, st, fs=17, rx=10)
    x = 160
    y = 24 + 4 * lv
    for st, t, dy in (('ok', '乘積不超過 12，計算 12 除以乘積', -26), ('badfill', '超過 12，執行 break', 0), ('dim', '不必產生的組合', 26)):
        s.legend(x, y + dy, [(st, t)], fs=14)
    return s
