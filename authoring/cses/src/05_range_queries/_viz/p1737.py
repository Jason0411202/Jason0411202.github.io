from viz import *

T0 = [2, 3, 1, 2, 5]
OPS = [(3, 1), (2, 1, 1, 5), (2, 2, 1, 5), (1, 2, 2, 5), (2, 1, 1, 5), (2, 2, 1, 5)]
OUT = [13, 13, 13, 15]
OPS2 = [(2, 1, 2, 3), (2, 2, 2, 3)]  # 接在範例之後的自訂查詢


class _Per:
    """與 AC 程式相同的持久化線段樹。tree[v] 是 (左子節點, 右子節點, 總和)，rng 只用來畫圖；arr 直接複製整個陣列，用來核對。"""

    def __init__(self, x):
        self.n, self.t, self.tree, self.rng = len(x), [0] + list(x), [], []
        self.root, self.arr = [self.build(1, len(x))], [list(x)]

    def new(self, l, r, s, lo, hi):
        self.tree.append((l, r, s))
        self.rng.append((lo, hi))
        return len(self.tree) - 1

    def build(self, lo, hi):
        if lo == hi:
            return self.new(0, 0, self.t[lo], lo, hi)
        m = (lo + hi) // 2
        lc = self.build(lo, m)
        rc = self.build(m + 1, hi)
        return self.new(lc, rc, self.tree[lc][2] + self.tree[rc][2], lo, hi)

    def update(self, v, lo, hi, pos, x):
        if lo == hi:
            return self.new(0, 0, x, lo, hi)
        m = (lo + hi) // 2
        lc, rc = self.tree[v][:2]
        if pos <= m:
            lc = self.update(lc, lo, m, pos, x)
        else:
            rc = self.update(rc, m + 1, hi, pos, x)
        return self.new(lc, rc, self.tree[lc][2] + self.tree[rc][2], lo, hi)

    def query(self, v, a, b):
        """回傳 (總和, 經過的節點, 取用的節點)。"""
        lo, hi = self.rng[v]
        if b < lo or hi < a:
            return 0, [], []
        if a <= lo and hi <= b:
            return self.tree[v][2], [], [v]
        L, R = self.query(self.tree[v][0], a, b), self.query(self.tree[v][1], a, b)
        return L[0] + R[0], [v] + L[1] + R[1], L[2] + R[2]

    def kids(self, v):
        return () if self.rng[v][0] == self.rng[v][1] else self.tree[v][:2]

    def path(self, v, pos):
        """從節點 v 走到負責位置 pos 的葉節點。"""
        out = [v]
        while self.kids(v):
            l, r = self.kids(v)
            v = l if pos <= self.rng[l][1] else r
            out.append(v)
        return out

    def reach(self, v):
        return [v] + [u for c in self.kids(v) for u in self.reach(c)]

    def leaves(self, v):
        return [self.tree[u][2] for u in self.reach(v) if not self.kids(u)]

    def do(self, op):
        k = op[1]
        if op[0] == 3:
            self.root.append(self.root[k - 1])
            self.arr.append(list(self.arr[k - 1]))
        elif op[0] == 1:
            self.root[k - 1] = self.update(self.root[k - 1], 1, self.n, op[2], op[3])
            self.arr[k - 1][op[2] - 1] = op[3]
        else:
            res = self.query(self.root[k - 1], op[2], op[3])
            assert res[0] == sum(self.arr[k - 1][op[2] - 1:op[3]])
            return res
        for v, a in zip(self.root, self.arr):
            assert self.leaves(v) == a


def _check():
    t = _Per(T0)
    old = list(t.tree)
    assert len(old) == 9 and t.root == [8]
    out = [r[0] for r in (t.do(op) for op in OPS + OPS2) if r]
    assert out == OUT + [4, 6]
    assert t.tree[:9] == old and t.root == [8, 12]
    assert t.rng[9:] == [(2, 2), (1, 2), (1, 3), (1, 5)]
    assert t.tree[9:] == [(0, 0, 5), (0, 9, 7), (10, 3, 8), (11, 7, 15)]


_check()

# 節點編號 → (層, 水平中心)。新節點放在它取代的舊節點右邊
POS = {8: (0, 252), 12: (0, 348), 4: (1, 132), 11: (1, 218), 7: (1, 442), 2: (2, 48), 10: (2, 134), 3: (2, 234), 5: (2, 400), 6: (2, 484),
       0: (3, 6), 1: (3, 92), 9: (3, 178)}
TWIN = {12: 8, 11: 4, 10: 2, 9: 1}  # 新節點取代的舊節點
BW, BH, DY = 72, 46, 90
LINE = dict(EDGES, idle=(C.LINE2, 1.8), pale=(C.VM, 2.6), teal=(C.T, 2.2), dim=(C.PAPER3, 1.4), warm=(C.O, 2.8))


class _View:
    """節點左上角是編號、右上角是負責的區間、中間是總和；上方的 root 以箭頭指向各陣列的根節點。"""

    def __init__(self, s, full, ops):
        """full 是修改完成後的樹，新節點 9 到 12 先放好但不顯示。"""
        self.s, self.t = s, full
        at = {v: (x - BW / 2, lv * DY) for v, (lv, x) in POS.items()}
        self.at = at
        shared = {0, 3, 7}
        self.e, self.b, self.no = {}, {}, {}
        for p in POS:
            for c in full.kids(p):
                d = 0 if c not in shared else 9 if p > 8 else -9
                self.e[p, c] = s.line(POS[p][1], at[p][1] + BH, POS[c][1] + d, at[c][1], stroke=C.LINE2, sw=1.8, cap='round', op=0 if p > 8 else 1)
        for v in sorted(POS):
            lo, hi = full.rng[v]
            x, y = at[TWIN.get(v, v)]
            b = Block(s, x, y, BW, BH, full.tree[v][2], 'plain', 18, 6, f'[{lo},{hi}]', side='right')
            self.no[v] = b.g.mono(7, 10, v, fs=13, fw=700, anchor='start', fill=C.V)
            self.b[v] = b.hide() if v > 8 else b
        # root 清單
        self.rx = [POS[8][1], POS[12][1]]
        s.mono(self.rx[0] - 40, -72, 'root', fs=16, fill=C.MUTED, anchor='end')
        self.root = [s.cell(x - 28, -89, 56, 34, 8, 'plain', 18) for x in self.rx]
        self.name = [s.label(x, -103, f'陣列 {i + 1}', fs=14, fill=C.MUTED) for i, x in enumerate(self.rx)]
        self.ar = [s.arrow(x, -53, self.rx[0] + (24 if i else 0), -4, stroke=C.INK3, sw=1.8) for i, x in enumerate(self.rx)]
        self.rows = []
        px = 520
        for i, op in enumerate(ops):
            c = s.cell(px, -108 + i * 39, 82, 31, ' '.join(map(str, op)), 'dim', 15)
            self.rows.append((c, s.mono(px + 91, -108 + i * 39 + 15.5, '', fs=17, fw=700, anchor='start', fill=C.G)))

    def second(self, on):
        for u in (self.root[1], self.name[1], self.ar[1]):
            u.show() if on else u.hide()

    def aim(self, i, v):
        """root[i] 改成 v，箭頭指向節點 v。"""
        self.root[i].text(v)
        self.ar[i].to(self.rx[i], -53, POS[v][1] + (24 if i and v == 8 else 0), -4)

    def start(self, *ids):
        for i, (c, _) in enumerate(self.rows):
            if i in ids:
                c.style('on')
            elif c.st == 'on':
                c.style('pale')

    def paint(self, **kw):
        """kw 是 {樣式: 節點清單}；其餘的舊節點是白色、新節點是青色。"""
        st = {v: 'teal' if v > 8 else 'plain' for v in self.b}
        for name, vs in kw.items():
            st.update({v: name for v in vs})
        for v, name in st.items():
            self.b[v].style(name)
            self.no[v].set(fill=C.WHITE if name in DARK else {'dim': C.FAINT, 'warm': C.O, 'teal': C.T}.get(name, C.V))

    def lines(self, **kw):
        """kw 是 {樣式: (父, 子) 的清單}；其餘的舊邊是灰色、新邊是青色。"""
        st = {e: 'teal' if e[0] > 8 else 'idle' for e in self.e}
        for name, es in kw.items():
            st.update({e: name for e in es})
        for e, name in st.items():
            self.e[e].set(stroke=LINE[name][0], sw=LINE[name][1])

    def grow(self, v):
        """建立新節點 v：由它取代的舊節點上複製出來，移到旁邊，再接上兩條邊。"""
        self.b[v].style('warm')
        self.no[v].set(fill=C.O)
        self.s.phase(30)
        self.b[v].show()
        self.s.phase(60)
        self.b[v].move(*self.at[v])
        self.s.phase(650)
        for c in self.t.kids(v):
            self.e[v, c].set(stroke=C.O, sw=2.8).show()

    def place(self, vs):
        """直接放好新節點與它們的邊。"""
        for v in vs:
            self.b[v].move(*self.at[v]).show()
            for c in self.t.kids(v):
                self.e[v, c].show()


def _full():
    t = _Per(T0)
    for op in OPS:
        t.do(op)
    return t


def _seq(vs):
    return '、'.join(map(str, vs))


def run():
    full, t = _full(), _Per(T0)
    s = Scene('範例的六筆操作：複製只多一個指向節點 8 的根；修改陣列 2 的位置 2 時新增節點 9 到 12，其餘沿用舊節點；最後兩個陣列的總和是 13 與 15')
    w = _View(s, full, OPS)
    w.second(False)
    w.paint()
    w.lines()
    s.step('`build` 先建好兩個子節點才建立父節點，依序產生節點 0 到 8。節點左上角是編號，右上角是負責的區間，中間是總和。`root` 記錄每個陣列的根節點編號。')
    # 複製
    w.start(0)
    t.do(OPS[0])
    assert t.root == [8, 8] and len(t.tree) == 9
    w.root[0].style('on')
    s.phase(500)
    w.second(True)
    w.root[1].style('warm')
    w.root[0].style('plain')
    s.step('複製陣列 1：把 `root[0]` 的值 8 加到 `root` 的最後面。兩個陣列都指向節點 8，沒有新增任何節點。')
    # 兩筆查詢
    w.start(1, 2)
    w.root[1].style('plain')
    for i in (1, 2):
        res = t.do(OPS[i])
        assert res == (OUT[i - 1], [], [8])
        w.rows[i][1].set(text=res[0])
    w.paint(on=[8])
    s.step('接著的兩筆查詢都是 [1, 5]，分別從 `root[0]` 與 `root[1]` 出發，都走到節點 8。它負責的區間恰好是 [1, 5]，所以都輸出 13。')
    # 修改
    w.start(3)
    path = t.path(t.root[1], 2)
    assert path == [8, 4, 2, 1]
    w.root[1].style('on')
    w.paint(pale=path)
    w.lines(on=list(zip(path, path[1:])))
    s.step(f'把陣列 2 的位置 2 改成 5：從 `root[1]` = 8 往下走到 [2, 2]，經過節點 {_seq(path)}。只有這四個節點的總和會改變，其餘節點都能沿用。')
    old = list(t.tree)
    t.do(OPS[3])
    assert t.tree == full.tree and t.tree[:9] == old and t.root == [8, 12]
    w.lines()
    w.paint(pale=path)
    w.grow(9)
    s.step('先建立新的葉節點 9，總和是新的值 5。舊的節點 1 仍是 3，因為陣列 1 還要使用。')
    texts = {10: '返回上一層，建立節點 10：右子節點換成 9，左子節點沿用節點 0，總和 {} + {} = {}。',
             11: '再往上一層，建立節點 11：左子節點換成 10，右子節點沿用節點 3，總和 {} + {} = {}。',
             12: '最後建立新的根節點 12：左子節點換成 11，右子節點沿用節點 7，總和 {} + {} = {}。'}
    for v in (10, 11, 12):
        l, r, tot = t.tree[v]
        keep = min(l, r)
        assert keep in (0, 3, 7) and max(l, r) == v - 1
        todo = path[:13 - v]  # 還沒有對應新節點的舊節點
        assert todo[-1] == TWIN[v]
        w.paint(pale=todo)
        w.lines()
        w.grow(v)
        w.paint(pale=todo, warm=[v])
        w.lines(warm=[(v, l), (v, r)])
        s.step(texts[v].format(t.tree[l][2], t.tree[r][2], tot))
    w.paint()
    w.lines()
    w.root[1].style('bad')
    s.phase(600)
    w.root[1].style('warm')
    w.aim(1, 12)
    s.step('`update` 回傳 12，`root[1]` 由 8 換成 12。陣列 1 的 `root[0]` 仍是 8，而且節點 0 到 8 完全沒有改變。')
    # 最後兩筆查詢
    for i, k, dark in ((4, 0, [9, 10, 11, 12]), (5, 1, [8, 4, 2, 1])):
        w.start(i)
        res = t.do(OPS[i])
        v = t.root[k]
        assert res[2] == [v] and res[0] == OUT[i - 2]
        w.rows[i][1].set(text=res[0])
        w.root[0].style('on' if k == 0 else 'plain')
        w.root[1].style('on' if k == 1 else 'plain')
        reach = set(t.reach(v))
        assert not reach & set(dark) and reach | set(dark) == set(range(13))
        w.paint(pale=[u for u in reach if u < 9], dim=dark, on=[v])
        w.lines(pale=[e for e in w.e if e[0] in reach and e[0] < 9], dim=[e for e in w.e if e[0] in dark])
        if k == 0:
            s.step(f'查詢陣列 1 的 [1, 5]：從節點 8 出發，輸出 {res[0]}。從節點 8 走得到的都是舊節點，葉節點由左到右是 {_seq(t.leaves(v))}，與修改前相同。')
        else:
            s.step(f'查詢陣列 2 的 [1, 5]：從節點 12 出發，輸出 {res[0]}。葉節點由左到右是 {_seq(t.leaves(v))}。青色是新節點，淺紫色的舊節點與陣列 1 共用。')
    return s


def query():
    t = _full()
    s = Scene('自訂的查詢 [2, 3]：從節點 8 出發取用節點 1 與 3，總和 4；從節點 12 出發取用節點 9 與 3，總和 6')
    w = _View(s, t, OPS2)
    w.place([9, 10, 11, 12])
    w.aim(1, 12)
    w.paint()
    w.lines()
    s.step('範例結束時的狀態：`root` 是 [8, 12]，青色是修改時新增的節點。右側是自訂的兩筆查詢，分別查詢兩個陣列的 [2, 3]。')
    for i, more in ((0, ''), (1, '節點 3 由兩個陣列共用。')):
        w.start(i)
        v = t.root[i]
        tot, seen, take = t.do(OPS2[i])
        assert (seen, take, tot) == (([8, 4, 2], [1, 3], 4), ([12, 11, 10], [9, 3], 6))[i]
        w.root[i].style('on')
        w.root[1 - i].style('plain')
        w.paint(pale=seen, on=take)
        w.lines(on=[e for e in w.e if e[0] in seen and e[1] in seen + take])
        w.rows[i][1].set(text=tot)
        s.step(f'查詢陣列 {i + 1}：從節點 {v} 出發，經過節點 {seen[1]} 與 {seen[2]}，取用節點 {take[0]} 與 {take[1]}，總和 {t.tree[take[0]][2]} + {t.tree[take[1]][2]} = {tot}。{more}')
    return s
