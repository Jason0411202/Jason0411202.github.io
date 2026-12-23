"""3416 All Letter Subgrid Count II：固定上下邊界後，每一行壓成一個字母集合，再以雙指標數出包含全部字母的區間。"""
from viz import C, Scene

GRID = ['ABBBC', 'BBBBC', 'BCAAA', 'AAAAA', 'AAAAA']
N, K, ABC = len(GRID), 3, 'ABC'
FULL = (1 << K) - 1
TOP, BOT = 1, 2


def _set(m):
    """遮罩對應的字母。"""
    return ''.join(c for b, c in enumerate(ABC) if m >> b & 1)


def _or(ms):
    v = 0
    for m in ms:
        v |= m
    return v


def _solve(g):
    """與 AC 程式相同。回傳每一組 (top, bot) 的個數，以及那一組的遮罩與每個右端點處理完的 (p, mid, right, suf)。"""
    n = len(g)
    count, detail = {}, {}
    for top in range(n):
        m, suf = [0] * n, [0] * n
        for bot in range(top, n):
            p, mid, right, total, log = 0, -1, 0, 0, []
            for r in range(n):
                m[r] |= 1 << ABC.index(g[bot][r])
                right |= m[r]
                while p <= r:
                    if p > mid:
                        mid = r
                        suf[r] = m[r]
                        for x in range(r - 1, p - 1, -1):
                            suf[x] = suf[x + 1] | m[x]
                        right = 0
                    if suf[p] | right != FULL:
                        break
                    p += 1
                assert [_or(m[x:r + 1]) == FULL for x in range(r + 1)] == [x < p for x in range(r + 1)]
                total += p
                log.append((p, mid, right, suf[:]))
            count[top, bot], detail[top, bot] = total, (m[:], log)
            assert total == sum(len({g[y][x] for y in range(top, bot + 1) for x in range(a, b + 1)}) == K
                                for a in range(n) for b in range(a, n))
    return count, detail


COUNT, DETAIL = _solve(GRID)
M, LOG = DETAIL[TOP, BOT]
P = [v[0] for v in LOG]
assert [_set(v) for v in M] == ['B', 'BC', 'AB', 'AB', 'AC'] and P == [0, 0, 2, 2, 4] and COUNT[TOP, BOT] == 8
assert sum(COUNT.values()) == 70


def _put(cells, m, style='on'):
    """三個格子依序是 A、B、C：有這個字母時實心並寫上字母，沒有時是空心。"""
    for b, c in enumerate(cells):
        have = m >> b & 1
        c.text(ABC[b] if have else '').style(style if have else 'ghost')
    return cells


def _stack(parent, x, y, m=0, style='on', w=54, h=26, gap=3):
    """直排的三個字母格。"""
    return _put([parent.cell(x, y + b * (h + gap), w, h, '', 'ghost', 16, 5) for b in range(K)], m, style)


def _bits(parent, x, y, m=0, style='on', w=34, h=30, gap=4):
    """橫排的三個字母格。"""
    return _put([parent.cell(x + b * (w + gap), y, w, h, '', 'ghost', 16, 5) for b in range(K)], m, style)


def squash():
    s = Scene('範例固定上邊界第 1 列、下邊界第 2 列，五行出現的字母依序是 B、BC、AB、AB、AC；左右邊界取第 1 到 2 行時，BC 與 AB 合併成 ABC，三種字母都有')
    idx = [str(i) for i in range(N)]
    t = s.table(0, 6, [list(r) for r in GRID], w=54, h=32, gap=5, first=(0, 0), rows=idx, cols=idx, style='dim', fs=18)
    for j in range(N):
        for i in range(TOP, BOT + 1):
            t[i, j].style('soft' if j in (1, 2) else 'plain')
    t.frame(TOP, 0, BOT, N - 1, color=C.V, pad=4)
    for i, name in ((TOP, 'top = 1'), (BOT, 'bot = 2')):
        s.mono(t.right + 14, t[i, 0].cy, name, fs=15, fill=C.V, anchor='start', fw=700)
    y = t.bottom + 34
    for j in range(N):
        s.arrow(t[N - 1, j].cx, t.bottom + 6, t[N - 1, j].cx, y - 6, stroke=C.V if j in (1, 2) else C.LINE2, sw=2)
        _stack(s, t[0, j].x, y, M[j], 'on' if j in (1, 2) else 'pale')
    s.label((t.x + t.right) / 2, y + 102, '每一行在這兩列出現的字母', fs=15, fill=C.INK3, fw=600)
    x0, w, step = t.right + 92, 54, 82
    s.label(x0 + step + w / 2, y - 22, '左右邊界取第 1 到 2 行', fs=15, fill=C.INK3, fw=700)
    for k, (name, m, st, color) in enumerate((('第 1 行', M[1], 'on', C.V), ('第 2 行', M[2], 'on', C.V), ('OR', M[1] | M[2], 'okfill', C.G))):
        x = x0 + k * step
        _stack(s, x, y, m, st, w=w)
        s.label(x + w / 2, y + 102, name, fs=15, fill=color, fw=600)
        if k:
            s.mono(x - (step - w) / 2, y + 42, '|='[k - 1], fs=21, fill=C.INK3, fw=700)
    assert M[1] | M[2] == FULL
    return s


def stairs():
    s = Scene('五行 B、BC、AB、AB、AC 的 15 個區間各自包含的字母：右端點 r 是 0 到 4 時，三種都有的左端點各有 0、0、2、2、4 個，都是從 0 開始的連續一段，而且隨著 r 增加只會變多')
    w, h, gap = 64, 36, 5
    vals = [[_set(_or(M[a:r + 1])) if a <= r else '' for a in range(N)] for r in range(N)]
    t = s.table(26, 24, vals, w=w, h=h, gap=gap, first=(0, 0), rows=[f'r = {r}' for r in range(N)], cols=[str(a) for a in range(N)], style='dim', fs=17, headfs=15)
    s.label((t.x + t.right) / 2 - 8, 6, '左端點', fs=15, fill=C.INK3, fw=700)
    s.mono((t.x + t.right) / 2 + 26, 6, 'l', fs=16, fill=C.INK3, fw=700)
    xp = t.right + 52
    s.label(xp, t.y - 15, '個數 p', fs=15, fill=C.G, fw=700)
    for r in range(N):
        for a in range(N):
            c = t[r, a]
            if a > r:
                c.hide()
            elif vals[r][a] == ABC:
                c.style('ok')
        assert [v == ABC for v in vals[r][:r + 1]] == [a < P[r] for a in range(r + 1)]
        s.mono(xp, t[r, 0].cy, P[r], fs=19, fill=C.G, fw=700)
    # 綠色區域的右緣是 p，往下只會往右移
    pts = [(t.x + P[r] * (w + gap) - gap / 2, t[r, 0].y) for r in range(N)]
    d = f'M{pts[0][0]} {pts[0][1] - 4}'
    for r in range(N):
        d += f' H{pts[r][0]} V{t[r, 0].y + h + gap / 2}'
    s.path(d, stroke=C.G, sw=3, join='round', cap='round')
    s.mono(xp, t.bottom + 24, f'{" + ".join(map(str, P))} = {sum(P)}', fs=17, fill=C.G, fw=700, anchor='end')
    return s


def noundo():
    s = Scene('兩種情況目前的 OR 都是 ABC、離開的行都是 BC，留下的行卻分別是 AB 與 A，所以只靠 OR 與離開的行推算不出留下的字母')
    cases = [(6, 3), (6, 1)]
    X = [94, 268, 474]
    for x, name, color in zip(X, ('目前的 OR', '離開的行', '留下的行'), (C.V, C.R, C.G)):
        s.label(x + 55, 8, name, fs=15, fill=color, fw=700)
    seen = set()
    for k, (out, stay) in enumerate(cases):
        y = 28 + k * 50
        s.label(0, y + 17, f'情況{"一二"[k]}', fs=15, fill=C.INK3, anchor='start', fw=600)
        for x, m, st in zip(X, (out | stay, out, stay), ('on', 'badfill', 'okfill')):
            _bits(s, x, y, m, st, h=34)
        seen.add((out | stay, out))
        assert out | stay == FULL
    assert seen == {(FULL, 6)} and cases[0][1] != cases[1][1]
    y = 28 + 50 + 34 + 10
    s.brace(X[0], X[1] + 110, y, '兩種情況完全相同', fs=15, color=C.INK3, fw=600)
    s.brace(X[2], X[2] + 110, y, '留下的卻不同', fs=15, color=C.G, fw=600)
    return s


def run():
    s = Scene('範例第 1、2 列的五行 B、BC、AB、AB、AC：右端點逐一加入，左段用後綴 OR、右段用 right 累積，合法的左端點個數是 0、0、2、2、4，共 8 個；所有上下邊界合計 70 個')
    x0, w, step = 58, 54, 70
    X = lambda j: x0 + j * step
    ys, yb, yf, yc = 34, 148, 172, 252
    col = [_stack(s, X(j), ys, M[j], 'plain') for j in range(N)]
    for j in range(N):
        s.mono(X(j) + w / 2, 134, j, fs=14, fill=C.MUTED)
    bar = {'L': s.rect(X(0), yb, w, 13, fill=C.VL, stroke=C.V, sw=1.6, rx=4, op=0),
           'R': s.rect(X(0), yb, w, 13, fill=C.TL, stroke=C.T, sw=1.6, rx=4, op=0)}
    s.mono(x0 - 12, yf + 16, 'suf', fs=16, fill=C.V, anchor='end', fw=700)
    suf = [s.cell(X(j), yf, w, 32, '', 'ghost', 16) for j in range(N)]
    pr = s.pointer(X(0) + w / 2, 29, 'r', up=False, color=C.T, fs=15).hide()
    pp = s.pointer(X(0) + w / 2, yf + 37, 'p', color=C.V, fs=15).hide()
    s.label(x0 - 12, yc + 16, '個數', fs=15, fill=C.G, anchor='end', fw=600)
    cnt = [s.cell(X(j), yc, w, 32, '', 'ghost', 17) for j in range(N)]
    # 右側：suf[p]、right 與兩者的 OR
    x1 = X(N) + 14
    pan = s.g(0, 0, op=1)
    lab, rng, row = {}, {}, {}
    for q, y, color, name in (('L', 34, C.V, 'suf[p]'), ('R', 84, C.T, 'right'), ('OR', 146, C.INK, '兩段的 OR')):
        lab[q] = pan.mono(x1, y + 7, name, fs=16, fill=color, anchor='start', fw=700) if q != 'OR' else \
            pan.label(x1, y + 15, name, fs=16, fill=color, anchor='start', fw=700)
        rng[q] = pan.label(x1, y + 27, '', fs=14, fill=C.MUTED, anchor='start')
        row[q] = _bits(pan, x1 + 96, y, 0)
    pan.line(x1, 130, x1 + 214, 130, stroke=C.LINE2, sw=1.8)
    yes, no = pan.mark(x1 + 226, 161, True, r=11), pan.mark(x1 + 226, 161, False, r=11)
    yes.hide()
    no.hide()
    vp = pan.var(x1, 200, 'p', 0, w=40, h=34, style='plain', namew=22)
    vm = pan.var(x1 + 84, 200, 'mid', -1, w=44, h=34, style='plain', namew=42)
    va = s.var(x1, yc - 1, '累加', 0, w=56, h=34, style='plain', namew=48)

    p, mid, right, total, sf, r = 0, -1, 0, 0, [None] * N, -1

    def draw(ok=None):
        """依目前的變數更新整個畫面，ok 是這一次檢查的結果（None 代表還沒檢查）。"""
        for j in range(N):
            _put(col[j], M[j], 'plain' if j > r else 'dim' if j < p else 'soft' if j <= mid else 'teal')
            have = p <= j <= mid and sf[j] is not None
            suf[j].text(_set(sf[j]) if have else '').style('ghost' if not have else 'on' if j == p else 'soft')
        for q, a, b in (('L', p, mid), ('R', max(mid + 1, p), r)):
            if a <= b:
                bar[q].set(x=X(a), width=X(b) + w - X(a)).show()
            else:
                bar[q].hide()
            rng[q].set(text=('左段' if q == 'L' else '右段') + (f' [{a}, {b}]' if a <= b else '是空的'))
        if r >= 0:
            pr.move(X(r) + w / 2).show()
            pp.move(X(p) + w / 2).show()
        left = sf[p] if p <= mid and sf[p] is not None else 0
        lab['L'].set(text=f'suf[{p}]')
        _put(row['L'], left, 'on')
        _put(row['R'], right, 'tealfill')
        if ok is None:
            _put(row['OR'], 0)
            yes.hide()
            no.hide()
        else:
            assert ok == (left | right == FULL)
            _put(row['OR'], left | right, 'okfill' if ok else 'badfill')
            (yes if ok else no).show()
            (no if ok else yes).hide()
        vp.set(p, 'plain')
        vm.set(mid, 'plain')

    def enter(i):
        """右端點換成第 i 行，加入右段。"""
        nonlocal r, right
        va.set(style='plain')
        if i:
            cnt[i - 1].style('idle')
        r = i
        right |= M[i]
        draw()
        s.phase(700)

    def build():
        """p 超過 mid，把 [p, r] 重建成新的左段。"""
        nonlocal mid, right
        assert p > mid
        mid = r
        right = 0
        for x in range(r, p - 1, -1):
            sf[x] = M[x] | (sf[x + 1] if x < r else 0)
            draw()
            vm.set(style='warm')
            suf[x].style('warm')
            if x > p:
                s.phase(700)

    def stop():
        """[p, r] 不包含全部字母，累加 p。"""
        nonlocal total
        draw(False)
        s.phase(500)
        total += p
        cnt[r].text(p).style('ok')
        va.set(total, 'warm')
        assert (p, mid, right) == LOG[r][:3] and all(sf[x] == LOG[r][3][x] for x in range(p, mid + 1))

    draw()
    rng['L'].set(text='')
    rng['R'].set(text='')
    s.step('每一行直排的三格是這一行出現的字母。右端點 r 逐行往右，每次要找出 p：左端點 0 到 p-1 都包含全部字母，從 p 開始就缺少字母。')
    enter(0)
    build()
    s.phase(500)
    stop()
    s.step('r = 0。p = 0 超過 `mid` = -1，代表還沒有左段，先把 [0, 0] 建成左段（紫條），`suf[0]` = B。缺少 A 與 C，p 停在 0，累加 0。')
    enter(1)
    stop()
    s.step('r = 1。第 1 行加入右段（青條），`right` = BC。兩段的 OR 是 B | BC = BC，還缺少 A，p 停在 0，累加 0。')
    enter(2)
    draw(True)
    s.step('r = 2。`right` = BC | AB = ABC，兩段的 OR 包含全部字母，左端點 0 合法，p 要往右移。')
    p = 1
    draw()
    vp.set(style='warm')
    s.phase(800)
    build()
    s.step('p 移到 1，超過 `mid` = 0，左段用完了。把 [1, 2] 重建成新的左段：由右往左算出 `suf[2]` = AB、`suf[1]` = ABC，`right` 歸零。')
    draw(True)
    s.phase(700)
    p = 2
    draw()
    s.phase(400)
    stop()
    s.step('`suf[1]` = ABC 合法，p 移到 2，改讀 `suf[2]` = AB，缺少 C，停止。左端點 0、1 合法，累加 2。')
    enter(3)
    stop()
    s.step('r = 3。`right` = AB，兩段的 OR 是 AB，仍然缺少 C，p 停在 2。左端點 0、1 合法，累加 2，合計 4。')
    enter(4)
    draw(True)
    s.step('r = 4。`right` = AB | AC = ABC，兩段的 OR 包含全部字母，左端點 2 合法，p 要往右移。')
    p = 3
    draw()
    vp.set(style='warm')
    s.phase(800)
    build()
    s.step('p 移到 3，超過 `mid` = 2，把 [3, 4] 重建成新的左段：`suf[4]` = AC、`suf[3]` = ABC，`right` 再次歸零。')
    draw(True)
    s.phase(700)
    p = 4
    draw()
    s.phase(400)
    stop()
    s.step('`suf[3]` = ABC 合法，p 移到 4，`suf[4]` = AC 缺少 B，停止。左端點 0 到 3 合法，累加 4，合計 0 + 0 + 2 + 2 + 4 = 8。')
    assert total == COUNT[TOP, BOT]
    pan.hide()
    pr.hide()
    pp.hide()
    for q in bar.values():
        q.hide()
    for j in range(N):
        _put(col[j], M[j], 'pale')
        suf[j].text('').style('ghost')
    va.set(style='ok')
    idx = [str(i) for i in range(N)]
    t = s.table(x1 + 8, 34, [[COUNT.get((a, b), '') for b in range(N)] for a in range(N)], w=36, h=32, gap=4, first=(0, 0), rows=idx, cols=idx, style='plain', fs=16)
    s.label((t.x + t.right) / 2, 18, '每一組上下邊界的個數', fs=15, fill=C.INK3, fw=700)
    s.mono(t.x - 10, t.y - 14, 'top', fs=13, fill=C.MUTED, anchor='end')
    s.mono(t.right + 10, t.y - 14, 'bot', fs=13, fill=C.MUTED, anchor='start')
    for a in range(N):
        for b in range(N):
            if a > b:
                t[a, b].hide()
    t[TOP, BOT].style('ok')
    s.mono(t.right, t.bottom + 20, f'合計 {sum(COUNT.values())}', fs=17, fill=C.G, fw=700, anchor='end')
    s.step('這一組上下邊界有 8 個。右表是每一組 (`top`, `bot`) 的個數，用同樣的方法算出，全部加起來是 70，與範例輸出相同。')
    return s
