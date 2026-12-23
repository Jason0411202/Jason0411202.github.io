"""1702 Tree Traversals：由前序與中序求後序。樹畫在中序陣列的正上方，每個節點對齊自己在中序中的位置。"""
from viz import C, Scene

PRE, INO, POST = [5, 3, 2, 1, 4], [3, 5, 1, 2, 4], [3, 1, 4, 2, 5]


def _solve(pre, ino):
    """與 AC 程式相同。回傳 (事件, 後序)，事件是 ('in', l, r, 進入時的 idx, root, p) 或 ('out', l, r, 離開時的 idx, root, p)。"""
    pos, idx, log, post = {v: i for i, v in enumerate(ino)}, 0, [], []

    def solve(l, r):
        nonlocal idx
        if l > r:
            return
        root = pre[idx]
        log.append(('in', l, r, idx, root, pos[root]))
        idx += 1
        p = pos[root]
        solve(l, p - 1)
        solve(p + 1, r)
        post.append(root)
        log.append(('out', l, r, idx, root, p))

    solve(0, len(pre) - 1)
    return log, post


def _shapes(n):
    """枚舉 n 個節點的所有二元樹，寫成 (左子樹, 右子樹)，空子樹是 None。"""
    if not n:
        return [None]
    return [(a, b) for k in range(n) for a in _shapes(k) for b in _shapes(n - 1 - k)]


def _walk(t, order, name):
    """依 order 走訪，節點的名稱是前序的順序。name 是遞增的計數器。"""
    if t is None:
        return []
    me = next(name)
    a, b = _walk(t[0], order, name), _walk(t[1], order, name)
    return {'pre': [me] + a + b, 'in': a + [me] + b, 'post': a + b + [me]}[order]


# 對 7 個節點以內的所有二元樹核對：後序正確，而且每一棵子樹進入時 idx 都指向子樹的根，恰好取用與節點數相同的元素
for _n in range(1, 8):
    for _t in _shapes(_n):
        _p, _i, _q = (_walk(_t, o, iter(range(_n))) for o in ('pre', 'in', 'post'))
        _log, _out = _solve(_p, _i)
        assert _out == _q
        _open = []
        for _k, _l, _r, _idx, _root, _pp in _log:
            if _k == 'in':
                # 目前這棵子樹的所有節點，在前序中是從 idx 開始的連續一段，第一個就是根
                assert sorted(_i[_l:_r + 1]) == list(range(_idx, _idx + _r - _l + 1)) and _p[_idx] == _root
                _open.append(_idx)
            else:
                assert _idx == _open.pop() + _r - _l + 1

LOG, OUT = _solve(PRE, INO)
assert OUT == POST


def cut():
    """範例的三種走訪：根、左子樹、右子樹各自在哪裡。"""
    n, root = len(PRE), PRE[0]
    p = INO.index(root)
    left, right = INO[:p], INO[p + 1:]
    assert left == [3] and right == [1, 2, 4] and PRE[1:1 + p] == [3] and PRE[1 + p:] == [2, 1, 4]
    s = Scene('範例的前序、中序與後序各排成一列。前序的第一個 5 是根，5 把中序分成左邊的 3 與右邊的 1 2 4，分別是左子樹與右子樹；後序依序是左子樹的 3、右子樹的 1 4 2，最後是根 5')
    kind = {v: 'on' if v == root else 'teal' if v in left else 'warm' for v in PRE}
    tone = {'on': C.V, 'teal': C.T, 'warm': C.O}
    name = {'on': '根', 'teal': '左子樹', 'warm': '右子樹'}

    def row(y, title, values, up):
        s.label(58, y + 23, title, fs=17, fw=700, anchor='end', fill=C.INK3)
        cs = s.cells(74, y, values, 50, 6, fs=20, h=46)
        for c, v in zip(cs, values):
            c.style(kind[v])
        i = 0
        while i < n:
            j = i
            while j + 1 < n and kind[values[j + 1]] == kind[values[i]]:
                j += 1
            k = kind[values[i]]
            text = name[k] if k == 'on' else f'{name[k]} {j - i + 1} 個'
            s.brace(cs[i].x + 2, cs[j].x + 48, y - 6 if up else y + 52, text, down=not up, color=tone[k], fs=15, fw=600)
            i = j + 1
        return cs

    a = row(34, '前序', PRE, True)
    b = row(134, '中序', INO, False)
    row(240, '後序', POST, False)
    s.arrow(a[0].cx + 6, 84, b[p].cx - 6, 130, stroke=C.V, sw=2.2, head=9)
    s.label(178, 108, '5 在中序的位置', fs=14, fw=600, fill=C.V, anchor='start')
    pos = {5: (508, 60), 3: (438, 146), 2: (608, 146), 1: (560, 232), 4: (656, 232)}
    s.zone([pos[v] for v in left], 34)
    s.zone([pos[v] for v in right], 34, fill=C.OL, stroke=C.OM)
    g = s.graph(pos, [(5, 3), (5, 2), (2, 1), (2, 4)], r=21, fs=19, edge='ink')
    for v in pos:
        g[v].style(kind[v])
    s.label(438, 200, '左子樹', fs=15, fw=600, fill=C.T)
    s.label(608, 286, '右子樹', fs=15, fw=600, fill=C.O)
    return s


def idx():
    """自訂的樹：處理完左子樹時，idx 恰好停在右子樹的根。"""
    pre, ino, edges = 'ABCDEFG', 'CDBEAFG', [('A', 'B'), ('A', 'F'), ('B', 'C'), ('B', 'E'), ('C', 'D'), ('F', 'G')]
    log, _ = _solve(pre, ino)
    whole, lft, rgt = log[0], log[1], next(e for e in log if e[0] == 'in' and e[4] == 'F')
    # 四個時間點的 idx：進入 A、進入左子樹、進入右子樹、離開 A
    stops = [whole[3], lft[3], rgt[3], log[-1][3]]
    assert stops == [0, 1, 5, 7] and [e[4] for e in (whole, lft, rgt)] == ['A', 'B', 'F']
    nl, nr = ino.index('A'), len(ino) - 1 - ino.index('A')
    assert (nl, nr) == (4, 2) and pre[1:1 + nl] == 'BCDE' and pre[1 + nl:] == 'FG'
    s = Scene('自訂的樹，根是 A，左子樹是 B C D E 共 4 個節點，右子樹是 F G 共 2 個節點。前序 A B C D E F G 上，idx 依序停在 A、B、F 與 G 的後面')
    size, gap, x0 = 52, 8, 66
    cx = lambda i: x0 + i * (size + gap) + size / 2
    depth = dict(A=0, B=1, F=1, C=2, E=2, G=2, D=3)
    pos = {v: (cx(ino.index(v)) + 30, 30 + 58 * depth[v]) for v in pre}
    s.zone([pos[v] for v in 'BCDE'], 28)
    s.zone([pos[v] for v in 'FG'], 28, fill=C.OL, stroke=C.OM)
    g = s.graph(pos, edges, r=19, fs=17, edge='ink')
    kind = {v: 'on' if v == 'A' else 'teal' if v in 'BCDE' else 'warm' for v in pre}
    for v in pre:
        g[v].style(kind[v])
    y = 294
    s.label(x0 - 14, y + 22, '前序', fs=16, fw=700, anchor='end', fill=C.INK3)
    cs = s.cells(x0, y, pre, size, gap, fs=19, h=44)
    for c, v in zip(cs, pre):
        c.style(kind[v])
    end = s.rect(cx(7) - size / 2, y, size, 44, fill='none', stroke=C.LINE2, rx=6, dash='5 5')
    for k, i in enumerate(stops):
        s.pointer(cx(i), y - 7, 'idx ' + '①②③④'[k], up=False, fs=15)
    s.brace(cs[0].x + 2, cs[0].x + size - 2, y + 50, '根 1 個', color=C.V, fs=15, fw=600)
    s.brace(cs[1].x + 2, cs[nl].x + size - 2, y + 50, f'左子樹 {nl} 個', color=C.T, fs=15, fw=600)
    s.brace(cs[nl + 1].x + 2, cs[-1].x + size - 2, y + 50, f'右子樹 {nr} 個', color=C.O, fs=15, fw=600)
    return s


def run():
    """範例：solve(l, r) 依序取出根，樹由上往下長出，左右都處理完才輸出。"""
    s = Scene('範例的遞迴過程：依序取出 5、3、2、1、4 當作根，左右子樹都處理完才輸出，得到後序 3 1 4 2 5')
    n = len(PRE)
    ino = s.arr(60, 232, INO, size=50, gap=12, h=46, first=0, style='plain', fs=21)
    for t in ino.index:
        t.set(y=295)  # 索引往下移，與外框留出空隙
    ino.low += 5
    s.label(46, 255, '中序', fs=17, fw=700, anchor='end', fill=C.INK3)
    depth, r0 = {5: 0, 3: 1, 2: 1, 1: 2, 4: 2}, 23
    pos = {v: (ino.cx(INO.index(v)), 34 + 70 * depth[v]) for v in PRE}
    drop = {v: s.line(x, y + r0 + 4, x, 224, stroke=C.LINE2, sw=1.4, dash='3 5').hide() for v, (x, y) in pos.items()}
    edges = [(5, 3), (5, 2), (2, 1), (2, 4)]
    g = s.graph(pos, edges, r=r0, fs=21, edge='ink')
    for e in edges:
        g.edge(*e).hide()
    up = {b: a for a, b in edges}
    pre = s.arr(432, 54, PRE, size=43, gap=4, first=0, style='plain', fs=20)
    s.label(421, 76, '前序', fs=17, fw=700, anchor='end', fill=C.INK3)
    ptr = pre.pointer(0, 'idx', up=False, fs=17)
    call = s.mono(432, 160, 'solve(0, 4)', fs=20, fill=C.V, fw=700, anchor='start')
    pv = s.mono(594, 160, '', fs=20, fill=C.V, fw=700, anchor='start')
    tray = s.tray(426, 226, n, w=43, h=44, gap=4)
    s.label(415, 255, '後序', fs=17, fw=700, anchor='end', fill=C.INK3)
    frame = ino.frame(0, n - 1)
    pp = ino.pointer(0, 'p', fs=17)
    pp.hide()
    out = {}
    for v in PRE:
        g[v].move(pre[PRE.index(v)].cx - r0, pre[0].cy - r0).hide()
        x, y = pos[v]
        out[v] = s.cell(x - 21.5, y - 22, 43, 44, v, 'okfill', 20).hide()
    done, wait = [], []

    def paint(l, r, p=None):
        """依目前的呼叫重畫中序：框內是根、左子樹、右子樹，框外的節點變淡，已輸出的是綠色。"""
        ino.fit(frame, l, r)
        call.set(text=f'solve({l}, {r})')
        pv.set(text='' if p is None else f'p = {p}')
        if p is None:
            pp.hide()
        else:
            ino.point(pp, p).show()
        for i, v in enumerate(INO):
            if v in done:
                st = 'ok'
            elif i == p:
                st = 'on'
            elif v in wait:
                st = 'soft'
            elif not l <= i <= r:
                st = 'dim'
            elif p is None:
                st = 'plain'
            else:
                st = 'teal' if i < p else 'warm'
            ino[i].style(st)

    def enter(l, r, i, root, p):
        """進入 solve(l, r)：框移過去，取出 pre[idx] 放進樹裡，再依 p 分成兩段。"""
        paint(l, r)
        for v in wait:
            g[v].style('soft')
        s.phase(600)
        pre[i].style('on')
        s.phase(500)
        g[root].style('on').show().move(pos[root][0] - r0, pos[root][1] - r0)
        s.phase(700)
        if root in up:
            g.edge(up[root], root).show()
        drop[root].show()
        pre[i].style('dim')
        pre.point(ptr, i + 1)
        s.phase(500)
        paint(l, r, p)

    def leave(l, r, root, p):
        """左右子樹都處理完，把根寫到後序。"""
        if root in wait:
            wait.remove(root)
            g[root].style('on')
            paint(l, r, p)
            s.phase(600)
        out[root].show().move(*tray.slot(len(done)))
        s.phase(600)
        done.append(root)
        g[root].style('ok')
        paint(l, r, p)

    paint(0, n - 1)
    s.step('右上是前序，`idx` 指向下一個要取用的元素。左下是中序，紫框是目前的 `solve(l, r)` 負責的範圍，樹會畫在中序的正上方。')
    say = {('in', 5): '取出 `pre[0]` = 5 當作根，`idx` 加 1。5 在中序的位置 p 是 1：左邊的 3 是左子樹，標成青色，右邊的 1 2 4 是右子樹，標成橙色。',
           ('in', 3): '先處理左子樹，呼叫 `solve(0, 0)`，取出 `pre[1]` = 3，接在 5 的左邊。5 還在等待左右子樹，標成淺紫色。',
           ('out', 3): '3 的左右兩段都是空的，兩個呼叫直接返回，不取用前序的元素。輸出 3，標成綠色。`idx` 仍然是 2，`pre[2]` 正是右子樹的根。',
           ('in', 2): '左子樹處理完，呼叫 `solve(2, 4)` 處理右子樹，取出 `pre[2]` = 2，接在 5 的右邊。2 的位置 p 是 3，左邊是 1，右邊是 4。',
           ('out', 1): '先往左，呼叫 `solve(2, 2)`，取出 `pre[3]` = 1。1 的左右兩段都是空的，輸出 1。',
           ('out', 4): '再往右，呼叫 `solve(4, 4)`，取出 `pre[4]` = 4。4 的左右兩段都是空的，輸出 4。',
           ('out', 2): '回到 `solve(2, 4)`。2 的左右子樹都已經輸出，接著輸出 2 自己。',
           ('out', 5): '回到 `solve(0, 4)`。5 的左右子樹都已經輸出，最後輸出 5。後序是 3 1 4 2 5，與範例相同。'}
    for kind, l, r, i, root, p in LOG:
        if kind == 'in':
            assert PRE[i] == root
            enter(l, r, i, root, p)
        else:
            leave(l, r, root, p)
        if root == PRE[0] and kind == 'out':
            frame.hide()
            pp.hide()
            call.set(text='')
            pv.set(text='')
            ptr.hide()
        if (kind, root) in say:
            s.step(say[kind, root])
        elif kind == 'in':
            s.phase(700)
        if kind == 'in' and l < r:
            wait.append(root)
    assert done == POST
    return s
