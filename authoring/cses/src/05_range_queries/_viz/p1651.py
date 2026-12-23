from viz import *

N, X = 8, [3, 2, 4, 5, 1, 1, 5, 3]
OPS, OUT = [(2, 4), (1, 2, 5, 1), (2, 4)], [5, 6]
W0, GAP = 52, 6


class Bit:
    """與 AC 程式相同的 add 與 sum，另外以 d 記錄 BIT 代表的差分。"""

    def __init__(self):
        self.b, self.d = [0] * (N + 1), [0] * (N + 1)

    def add(self, k, delta):
        if k <= N:
            self.d[k] += delta
        while k <= N:
            self.b[k] += delta
            k += k & -k

    def sum(self, k):
        s = 0
        while k > 0:
            s += self.b[k]
            k -= k & -k
        return s


def _check():
    t, now, out = Bit(), [0, *X], []
    for op in OPS:
        if op[0] == 1:
            _, a, b, u = op
            t.add(a, u)
            t.add(b + 1, -u)
            for i in range(a, b + 1):
                now[i] += u
        else:
            out.append(X[op[1] - 1] + t.sum(op[1]))
        assert all(X[k - 1] + t.sum(k) == now[k] and t.sum(k) == sum(t.d[1:k + 1]) for k in range(1, N + 1))
        assert all(t.b[k] == sum(t.d[k - (k & -k) + 1:k + 1]) for k in range(1, N + 1))
    assert out == OUT
    return now[1:]


NEW = _check()


def diff():
    _, a, b, u = OPS[1]
    s = Scene('[2, 5] 全部加 1 拆成兩次修改：從位置 2 開始全部加 1，從位置 6 開始全部減 1，兩者在位置 6 到 8 抵銷')
    size, gap, x0 = 44, 6, 142
    q = s.arr(x0, 0, X, size=size, gap=gap, h=38, fs=18)
    q.brace(a, b, f'[{a}, {b}] 全部加 {u}', down=False, color=C.G, fs=15, fw=600)
    right = q[N].x + size
    s.label(x0 - 16, q[1].cy, '初始值', fs=15, anchor='end')
    rows = [(a, u, 82, 'warm', 'warmfill', C.O), (b + 1, -u, 130, 'bad', 'badfill', C.R)]
    total = [0] * (N + 1)
    for at, v, y, light, dark, color in rows:
        s.mono(x0 - 16, y + 9, f'add({at}, {v})', fs=15, fw=600, anchor='end', fill=color)
        s.label(x0 - 16, y + 29, f'差分的位置 {at} 加上 {v}', fs=13, fill=C.INK3, anchor='end')
        for i in range(at, N + 1):
            s.cell(q[i].x, y, size, 38, f'{v:+d}', dark if i == at else light, 17)
            total[i] += v
        s.label(right + 14, y + 19, f'位置 {at} 到 {N} 都{"加" if v > 0 else "減"} {abs(v)}', fs=14, fill=color, anchor='start', fw=600)
    s.line(x0 - 4, 180, right + 4, 180, stroke=C.INK3, sw=1.8)
    y = 192
    s.label(x0 - 16, y + 19, '新的值', fs=15, anchor='end')
    for i in range(1, N + 1):
        v = X[i - 1] + total[i]
        assert v == NEW[i - 1] and (total[i] != 0) == (a <= i <= b)
        s.cell(q[i].x, y, size, 38, v, 'ok' if total[i] else 'idle', 18)
    s.label(right + 14, y + 19, f'只有 [{a}, {b}] 改變', fs=14, fill=C.G, anchor='start', fw=600)
    return s


def run():
    s = Scene('範例的三筆操作：查詢位置 4 得到 5，[2, 5] 加 1 時更新差分的位置 2 與位置 6，再查詢位置 4 得到 6')
    t = Bit()
    x0 = 74
    f = s.fenwick(x0, 0, N, w=W0, gap=GAP, vals={k: 0 for k in range(1, N + 1)}, index=False)
    d = s.arr(x0, f.bottom + 24, t.d[1:], size=W0, gap=GAP, h=34, fs=17, index=False)
    q = s.arr(x0, d[1].y + 48, X, size=W0, gap=GAP, h=34, fs=17)
    s.label(x0 - 14, f.bottom / 2, 'BIT', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, d[1].cy, '差分', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, q[1].cy, '初始值', fs=14, fill=C.MUTED, anchor='end')
    px = f.right + 26
    rows = []
    for i, op in enumerate(OPS):
        c = s.cell(px, i * 40, 84, 32, ' '.join(map(str, op)), 'dim', 15)
        rows.append((c, s.mono(px + 94, i * 40 + 16, '', fs=17, fw=700, anchor='start', fill=C.G)))
    va = s.var(px, 210, 'x[4]', '', w=44, h=32, namew=62, style='teal').hide()
    vb = s.var(px, 250, 'sum(4)', '', w=44, h=32, namew=62, style='soft').hide()
    s.step('最下排是初始值 `x`，中間是修改造成的差分，一開始全部是 0。BIT 的每個方塊是正下方那一段差分的總和，所以也全部是 0。右側是三筆操作。')

    def clear(i):
        f.style(range(1, N + 1), 'plain')
        d.style(1, N, 'idle')
        q.style(1, N, 'idle')
        va.hide()
        vb.hide()
        rows[i][0].style('on')
        if i:
            rows[i - 1][0].style('pale')

    def ask(i, k):
        clear(i)
        d.style(1, k, 'soft')
        f.style(f.query(k), 'on')
        q[k].style('teal')
        va.set(X[k - 1]).show()
        vb.set(t.sum(k)).show()
        res = X[k - 1] + t.sum(k)
        rows[i][1].set(text=res)
        return res

    def change(k, v):
        t.add(k, v)
        d[k].text(t.d[k]).style('warm')
        for j in f.update(k):
            s.phase(420)
            f[j].text(t.b[j]).style('warm')

    k = OPS[0][1]
    assert f.query(k) == [4]
    res = ask(0, k)
    s.step(f'查詢位置 {k}：紫色的 `bit[4]` 是前 {k} 項差分的總和，所以 `sum({k})` = {t.sum(k)}。青色是初始值 `x[{k}]` = {X[k - 1]}，輸出 {X[k - 1]} + {t.sum(k)} = {res}。')
    _, a, b, u = OPS[1]
    clear(1)
    change(a, u)
    assert f.update(a) == [2, 4, 8] and [t.b[j] for j in (2, 4, 8)] == [1, 1, 1]
    s.step(f'[{a}, {b}] 加 {u}，先呼叫 `add({a}, {u})`：差分的位置 {a} 加上 {u}。範圍包含位置 {a} 的方塊是 `bit[2]`、`bit[4]`、`bit[8]`，也都加上 {u}。')
    clear(1)
    s.phase(300)
    change(b + 1, -u)
    assert f.update(b + 1) == [6, 8] and (t.b[6], t.b[8]) == (-1, 0)
    s.step(f'再呼叫 `add({b + 1}, {-u})`：差分的位置 {b + 1} 加上 {-u}。範圍包含位置 {b + 1} 的方塊是 `bit[6]` 與 `bit[8]`，`bit[8]` 由 1 變回 0。')
    old, k = res, OPS[2][1]
    res = ask(2, k)
    assert [old, res] == OUT and t.d[1:k + 1] == [0, 1, 0, 0] and t.sum(6) == t.b[6] + t.b[4] == 0
    s.step(f'再次查詢位置 {k}：前 {k} 項差分是 {"、".join(map(str, t.d[1:k + 1]))}，總和存在 `bit[4]`，所以 `sum({k})` = {t.sum(k)}，輸出 {X[k - 1]} + {t.sum(k)} = {res}。')
    return s
