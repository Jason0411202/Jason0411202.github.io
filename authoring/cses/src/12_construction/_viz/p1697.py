"""1697 Chess Tournament：Havel-Hakimi 演算法，取出剩餘場數最多的選手，與其餘剩餘場數最多的 d 位各下一場。"""
import itertools
import math

from viz import C, Scene

X = [1, 3, 2, 0, 2]


def _play(x):
    """與程式相同，回傳 (對局, 每一輪的 (v, d, 對手, 開始前的剩餘場數), 是否有解)。"""
    left = {i: v for i, v in enumerate(x, 1)}
    games, log = [], []
    while any(left.values()):
        order = sorted((i for i in left if left[i]), key=lambda i: (left[i], i), reverse=True)
        v, rest = order[0], order[1:]
        d = left[v]
        log.append((v, d, rest[:d], dict(left)))
        if len(rest) < d:
            return games, log, False
        for u in rest[:d]:
            games.append((v, u))
            left[u] -= 1
        left[v] = 0
    return games, log, True


def _check():
    for n in range(1, 6):
        pairs = list(itertools.combinations(range(1, n + 1), 2))
        good = set()
        for mask in range(1 << len(pairs)):
            deg = [0] * (n + 1)
            for k, (a, b) in enumerate(pairs):
                if mask >> k & 1:
                    deg[a] += 1
                    deg[b] += 1
            good.add(tuple(deg[1:]))
        for x in itertools.product(range(n + 1), repeat=n):
            games, _, ok = _play(list(x))
            assert ok == (x in good)
            if ok:
                assert len({frozenset(g) for g in games}) == len(games)
                assert all(sum(i in g for g in games) == x[i - 1] for i in range(1, n + 1))


_check()


def _circle(n, cx, cy, r):
    return {i: (cx + r * math.sin(2 * math.pi * (i - 1) / n), cy - r * math.cos(2 * math.pi * (i - 1) / n)) for i in range(1, n + 1)}


def run():
    games, log, ok = _play(X)
    assert ok and games == [(2, 5), (2, 3), (2, 1), (5, 3)]
    s = Scene('範例推演：選手 2 先與選手 5、3、1 各下一場，選手 5 再與選手 3 下一場，得到 4 場對局')
    pos = _circle(5, 150, 134, 94)
    g = s.graph(pos, [(2, 5), (2, 3), (2, 1), (5, 3)], r=20, fs=18)
    for a, b in games:
        g.edge(a, b).hide()
    side = {1: 'up', 2: 'right', 3: 'down', 4: 'down', 5: 'left'}
    tag = {i: g.tag(i, X[i - 1], side=side[i], fs=18) for i in range(1, 6)}
    left = dict(enumerate(X, 1))
    q = s.queue(330, 40, 4, w=66, h=38, gap=8, fs=16, title='pq：(剩餘場數, 編號)', key=lambda t: (-t[0], -t[1]))
    bk = s.tray(330, 128, 2, w=66, h=38, gap=8, title='back')
    vv = s.var(516, 150, 'v', '', w=44, h=36)
    dv = s.var(612, 150, 'd', '', w=44, h=36)
    s.label(330, 208, 'games', fs=14, fill=C.MUTED, anchor='start', mono=True)
    out = [s.cell(330 + k * 86, 222, 78, 34, '', 'ghost', fs=17) for k in range(4)]
    for i, x in left.items():
        if x:
            q.push((x, i), f'{x}, {i}')
    g[4].style('dim')
    tag[4].set(fill=C.FAINT)
    assert q.values() == [(3, 2), (2, 5), (2, 3), (1, 1)]
    s.step('圓點是選手，橙色數字是剩餘場數。選手 4 不下棋，其餘四位放進 `pq`，剩餘場數多的在前，相同時編號大的在前。')

    def take(v, d):
        q.pop()
        g[v].style('on')
        vv.set(v, 'on')
        dv.set(d, 'soft')

    take(2, 3)
    s.step('取出 (3, 2)：選手 2 還要下 `d` = 3 場。`pq` 中還有 3 位選手，人數足夠。')
    back = []
    k = 0
    for t, u in enumerate((5, 3, 1)):
        left[u] -= 1
        g.edge(2, u).show().style('on')
        g[u].style('soft')
        c = q[0]
        q.pop()
        tag[u].set(text=left[u])
        if left[u]:
            back.append(s.cell(*bk.slot(len(back)), 66, 38, f'{left[u]}, {u}', 'warm', fs=16))
            back[-1].hide().show()
        out[k].text(f'2 {u}').style('soft')
        k += 1
        s.phase(420)
    left[2] = 0
    tag[2].set(text=0)
    s.step('依序取出選手 5、3、1，各與選手 2 下一場，剩餘場數減 1。還沒下完的選手 5 與 3 先存在 `back`，選手 1 已經下完。')
    for c in back:
        c.hide()
    for u in (5, 3):
        q.push((left[u], u), f'{left[u]}, {u}')
        g[u].style('plain')
        tag[u].set(fill=C.O)
    g[2].style('dim')
    g[1].style('dim')
    for u in (1, 2):
        tag[u].set(fill=C.FAINT)
    for u in (5, 3, 1):
        g.edge(2, u).style('ink')
    for c in out[:3]:
        c.style('plain')
    vv.set('', 'ghost')
    dv.set('', 'ghost')
    s.step('三位對手全部取完之後，才把 `back` 放回 `pq`。選手 2 已經處理完，之後的對局都與選手 2 無關，不會重複。')
    take(5, 1)
    q.pop()
    left[5] = left[3] = 0
    tag[5].set(text=0)
    tag[3].set(text=0)
    g[3].style('soft')
    g.edge(5, 3).show().style('on')
    out[3].text('5 3').style('soft')
    s.step('取出 (1, 5)：選手 5 還要下 1 場，對手是 `pq` 最前面的選手 3。兩人的剩餘場數都變成 0，不必放回。')
    assert not any(left.values()) and not len(q)
    for i in range(1, 6):
        g[i].style('ok' if i != 4 else 'dim')
        tag[i].set(text=X[i - 1], fill=C.G if i != 4 else C.FAINT)
    for a, b in games:
        g.edge(a, b).style('ok')
    for c in out:
        c.style('ok')
    vv.set('', 'ghost')
    dv.set('', 'ghost')
    s.step('`pq` 是空的，全部安排完成，共 4 場。綠色數字是每位選手實際下的場數，與要求的 1、3、2、0、2 相同。')
    return s


def swap():
    s = Scene('v 與 u 下棋、沒有與 w 下棋時，w 的對手中找得到 u 沒有下過的 z，把 v–u 與 w–z 改成 v–w 與 u–z，四個人的場數都不變')
    pos = {'v': (40, 34), 'u': (232, 34), 'w': (40, 186), 'z': (232, 186), 'a': (136, 110)}
    g = s.graph(pos, [('v', 'u'), ('w', 'z'), ('u', 'a'), ('w', 'a'), ('v', 'w'), ('u', 'z'), ('u', 'w')], r=20, fs=18, bend={('u', 'w'): 66})
    base = {('v', 'u'), ('w', 'z'), ('u', 'a'), ('w', 'a')}

    def show(es, hot=(), st='on'):
        for a, b in (('v', 'u'), ('w', 'z'), ('u', 'a'), ('w', 'a'), ('v', 'w'), ('u', 'z'), ('u', 'w')):
            ed = g.edge(a, b)
            if (a, b) in es:
                ed.show().style(st if (a, b) in hot else 'ink')
            else:
                ed.hide()

    def lists(es):
        nb = {k: [b if a == k else a for a, b in es if k in (a, b)] for k in ('w', 'u')}
        return nb

    X0, W = 340, 50
    s.label(X0 - 14, 50, 'w 的對手', fs=15, fill=C.INK3, anchor='start', fw=700)
    s.label(X0 - 14, 132, 'u 的對手', fs=15, fill=C.INK3, anchor='start', fw=700)
    rows = {}
    for key, y in (('w', 68), ('u', 150)):
        rows[key] = [s.cell(X0 - 14 + k * (W + 8), y, W, 38, '', 'plain', fs=18) for k in range(3)]
    cnt = {'w': s.label(X0 + 178, 87, '', fs=15, fill=C.MUTED, anchor='start'), 'u': s.label(X0 + 178, 169, '', fs=15, fill=C.MUTED, anchor='start')}

    def fill(es, order):
        nb = lists(es)
        for key in ('w', 'u'):
            assert sorted(nb[key]) == sorted(order[key])
            for k, c in enumerate(rows[key]):
                if k < len(order[key]):
                    c.show()
                    c.text(order[key][k]).style('plain')
                else:
                    c.hide()
            cnt[key].set(text=f'共 {len(nb[key])} 場', fill=C.MUTED)

    show(base, {('v', 'u')})
    g['v'].style('on')
    g['u'].style('soft')
    g['w'].style('warm')
    order = {'w': ['a', 'z'], 'u': ['a', 'v']}
    fill(base, order)
    s.step('某一組合法的安排中，紫色的 v 與 u 下棋，卻沒有與 w 下棋，而 w 的場數不少於 u。右側是 w 與 u 的對手名單，這裡都是 2 場。')
    rows['u'][1].style('dim')
    rows['w'][1].style('warmfill')
    g['z'].style('warm')
    cnt['u'].set(text='扣除 v，剩 1 位')
    cnt['w'].set(text='2 位', fill=C.O)
    s.step('u 的名單扣除 v 之後比 w 的名單短，所以 w 的名單中一定有一位不在 u 的名單裡，稱為 z。z 與 w 下棋，沒有與 u 下棋。')
    now = (base - {('v', 'u'), ('w', 'z')}) | {('v', 'w'), ('u', 'z')}
    show(now, {('v', 'w'), ('u', 'z')}, 'ok')
    fill(now, {'w': ['a', 'v'], 'u': ['a', 'z']})
    for key in ('w', 'u'):
        rows[key][1].style('ok')
    s.step('把 v–u、w–z 兩場改成 v–w、u–z。這兩場原本都不存在，不會重複；四個人的場數都不變，v 的對手由 u 換成了 w。')
    more = base | {('u', 'w')}
    show(more, {('v', 'u')})
    fill(more, {'w': ['u', 'a', 'z'], 'u': ['w', 'a', 'v']})
    rows['w'][0].style('dim')
    rows['u'][0].style('dim')
    rows['u'][2].style('dim')
    rows['w'][2].style('warmfill')
    cnt['w'].set(text='扣除 u，剩 2 位', fill=C.O)
    cnt['u'].set(text='扣除 w、v，剩 1 位')
    s.step('u 與 w 也互相下棋時，兩份名單各自扣除對方，u 的名單再扣除 v，w 剩下的仍然比較多，同樣找得到 z，可以用相同的方式交換。')
    return s


def stuck():
    s = Scene('兩個無解的例子：x = 4 4 2 1 1 的第二輪，選手 1 還要下 3 場，只剩 1 位選手可選；x = 2 2 1 最後剩下選手 1 還要下 1 場，沒有任何對手')
    for k, x in enumerate(([4, 4, 2, 1, 1], [2, 2, 1])):
        games, log, ok = _play(x)
        assert not ok and len(log) == 2
        v, d, rest, left = log[-1]
        x0 = 14 + k * 356
        pos = _circle(len(x), x0 + 116, 124, 76)
        s.label(x0 + 116, -18, 'x = ' + ' '.join(map(str, x)), fs=17, fw=700, fill=C.INK3, mono=True)
        g = s.graph(pos, games, r=19, fs=17, edge='ink')
        side = {1: 'up', 2: 'right', 3: 'down', 4: 'down', 5: 'left'} if len(x) == 5 else {1: 'up', 2: 'right', 3: 'left'}
        for i in range(1, len(x) + 1):
            g.tag(i, left[i], side=side[i], fs=17, color=C.R if i == v else C.O if left[i] else C.FAINT)
            g[i].style('bad' if i == v else 'warm' if left[i] else 'dim')
        s.label(x0 + 178, 34, f'選手 {v} 還要 {d} 場', fs=15, fill=C.R, anchor='start', fw=700)
        s.label(x0 + 178, 58, f'還要下棋的對手：{len(rest)} 位', fs=14, fill=C.MUTED, anchor='start')
        if k:
            assert sum(x) % 2 == 1
            s.label(x0 + 178, 82, '場數總和 5 是奇數', fs=14, fill=C.MUTED, anchor='start')
    return s
