"""2194 Minimum Euclidean Distance：掃描線由左往右，右側的 active 依 y 排序並與 y 座標對齊，只比較落在範圍內的點。"""
import math

from viz import C, Scene

PTS = sorted([(2, 1), (4, 4), (1, 2), (6, 3)])
ANS = 2
INF = 2 ** 63 - 1

# 自訂的例子：掃描到 (15, 9) 時，左邊已經處理過 9 個點，目前的最小距離是 5
SMALL = sorted([(1, 1), (1, 17), (3, 8), (5, 14), (10, 1), (10, 17), (11, 8), (13, 13), (14, 4), (15, 9), (17, 5), (18, 15), (20, 10)])
CUR = (15, 9)


def _dist2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def _scan(p, stop=None):
    """與程式相同的掃描。逐點回傳 {點, d, 移除的點, 移除後的 active, 檢查的點, 之後的 Min}，active 依 y 由小到大。"""
    active, Min, l, out = set(), INF, 0, []
    for q in p:
        d = int(math.sqrt(float(Min))) + 1
        gone = []
        while q[0] - p[l][0] > d:
            active.discard((p[l][1], p[l][0]))
            gone.append(p[l])
            l += 1
        rest = [(x, y) for y, x in sorted(active)]
        check = [r for r in rest if q[1] - d <= r[1] <= q[1] + d]
        old = Min
        for r in check:
            Min = min(Min, _dist2(q, r))
        out.append(dict(q=q, d=d, gone=gone, rest=rest, check=check, old=old, Min=Min))
        active.add((q[1], q[0]))
        if q == stop:
            break
    return out


RUN = _scan(PTS)
assert RUN[-1]['Min'] == ANS == min(_dist2(a, b) for i, a in enumerate(PTS) for b in PTS[:i])
NOW = _scan(SMALL, CUR)[-1]
DONE = SMALL[:SMALL.index(CUR)]
assert NOW['old'] == 25 == min(_dist2(a, b) for i, a in enumerate(DONE) for b in DONE[:i]) and NOW['d'] == 6
assert len(DONE) == 9 and len(NOW['rest']) == 5 and NOW['check'] == [(14, 4), (11, 8), (13, 13)] and NOW['Min'] == 17


def _name(q):
    return f'({q[0]}, {q[1]})'


class _Active:
    """右側的 active：每個點的格子與它在平面上的 y 座標對齊，所以由下到上就是依 y 由小到大。"""

    def __init__(self, s, p, x, w=66, h=26, fs=15):
        self.s, self.p, self.x, self.w, self.h, self.fs = s, p, x, w, h, fs
        s.rect(x - 8, p.y - 6, w + 16, p.h + 12, fill=C.PAPER2, stroke=C.LINE2, sw=1.4, rx=10)
        s.mono(x + w / 2, p.y - 22, 'active', fs=15, fill=C.INK3, fw=600)
        self.range = s.rect(x - 8, p.y - 6, w + 16, p.h + 12, fill='none', stroke=C.O, sw=2.6, rx=10, op=0)

    def cell(self, q, style='pale'):
        return self.s.cell(self.x, self.p.at(*q)[1] - self.h / 2, self.w, self.h, _name(q), style, fs=self.fs)

    def frame(self, lo, hi, pad=0):
        """橙框圍住 y 座標 lo 到 hi。"""
        a, b = self.p.at(0, hi)[1], self.p.at(0, lo)[1]
        self.range.set(y=a - pad, height=b - a + 2 * pad).show()


def filter():
    q, d = CUR, NOW['d']
    lo, hi = q[1] - d, q[1] + d
    s = Scene('自訂的例子：掃描線停在 (15, 9)，d 是 6。左邊 9 個點之中，4 個的 x 差超過 6 而移除，2 個的 y 差超過 6 不必檢查，只剩 3 個要比較')
    p = s.plane(40, 40, 0, 21, 0, 18, unit=18, step=3, ticks=3, origin='O')
    p.rect(q[0] - d, 0, q[0], 18, 'pale').r.set(fill_opacity=0.45, stroke='none')
    p.rect(q[0] - d, lo, q[0], hi, 'soft').r.set(fill_opacity=0.9)
    act = _Active(s, p, 500, w=80, h=24, fs=14)
    act.frame(lo, hi)
    for r in NOW['rest']:
        near = r in NOW['check']
        x, y = p.at(*r)
        s.line(x + 9, y, act.x - 10, y, stroke=C.OM if near else C.LINE, sw=1.4, dash='3 4')
        act.cell(r, 'warm' if near else 'plain')
        if near:
            p.seg(r, q, 'warm', sw=2)
    p.vline(q[0], 'warm', over=8).set(sw=1.8)
    for r in SMALL:
        style = 'on' if r == q else 'open' if r > q else 'warm' if r in NOW['check'] else 'soft' if r in NOW['rest'] else 'dim'
        p.dot(r, style=style, r=7 if r == q else 6)
    s.label(p.at(*q)[0] + 13, p.at(*q)[1] - 15, 'p[i]', fs=15, fill=C.V, anchor='start', mono=True, fw=700)
    s.label(p.at(q[0], 0)[0], p.y - 20, '掃描線', fs=14, fill=C.O, fw=600)
    s.label(p.at(4.4, 0)[0], p.at(0, 11)[1], 'x 差超過 6', fs=14, fill=C.MUTED)
    s.label(p.at(18.3, 0)[0], p.at(0, 12.2)[1], '還沒處理', fs=14, fill=C.MUTED)
    for v in (16, 2):
        s.label(p.at(q[0] - d / 2, 0)[0], p.at(0, v)[1], 'y 差超過 6', fs=14, fill=C.MUTED)
    # 尺寸：矩形的寬 d 與上下各 d
    y = p.y + p.h + 30
    s.brace(p.at(q[0] - d, 0)[0], p.at(q[0], 0)[0], y - 4, f'd = {d}', color=C.V, fs=14, mono=True, fw=600)
    x = act.x + act.w + 22
    for a, b in ((q[1], hi), (lo, q[1])):
        ya, yb = p.at(0, b)[1], p.at(0, a)[1]
        s.path(f'M{x} {ya + 3} h8 V{yb - 3} h-8', stroke=C.O, sw=1.6, join='round')
        s.mono(x + 18, (ya + yb) / 2, f'd = {d}', fs=14, fill=C.O, anchor='start', fw=600)
    return s


def pack():
    D, d = 5, NOW['d']
    side = d / 2
    diag = side * math.sqrt(2)
    assert diag < D and round(diag, 1) == 4.2
    x0, y0 = CUR[0] - d, CUR[1] - d
    s = Scene('左圖把寬 6、高 12 的矩形切成 8 個邊長 3 的小正方形，每格最多一個點；右圖把一格放大，兩個點最遠是對角線的 4.2，比最小距離 5 還近，不可能同時存在')
    p = s.plane(60, 46, 0, 6, 0, 12, unit=25, axes=False, ticks=0, step=20)
    seen = set()
    for r in NOW['check']:
        k = (int((r[0] - x0) // side), int((r[1] - y0) // side))
        assert k not in seen and (r[0] - x0) % side and (r[1] - y0) % side
        seen.add(k)
    for i in range(2):
        for j in range(4):
            p.rect(i * side, j * side, (i + 1) * side, (j + 1) * side, 'warm' if (i, j) in seen else 'pale').r.set(stroke=C.VM, sw=1.6)
    p.rect(0, 0, 6, 12, 'soft').r.set(fill='none', sw=2.4)
    for r in NOW['check']:
        p.dot((r[0] - x0, r[1] - y0), style='warm', r=7)
    p.dot((6, 6), style='on', r=8)
    s.mono(p.at(6, 6)[0] + 15, p.at(6, 6)[1], 'p[i]', fs=16, fill=C.V, anchor='start', fw=700)
    s.label(p.x + p.w / 2, 14, '8 格，每格最多一個點', fs=16, fill=C.G, fw=700)
    s.brace(p.x, p.x + p.w, p.y + p.h + 6, f'd = {d}', color=C.V, fs=15, mono=True, fw=600)
    x = p.x - 10
    s.path(f'M{x} {p.y} h-8 V{p.y + p.h} h8', stroke=C.V, sw=1.4, join='round')
    s.mono(x - 14, p.y + p.h / 2, f'2d = {2 * d}', fs=15, fill=C.V, anchor='end', fw=600)

    # 右圖：一個小正方形放大
    q = s.plane(396, 76, 0, 3, 0, 3, unit=72, axes=False, ticks=0, step=20)
    s.label(q.x + q.w / 2, 14, '同一格放兩個點', fs=16, fill=C.R, fw=700)
    q.rect(0, 0, 3, 3, 'pale').r.set(stroke=C.VM, sw=2)
    q.seg((0, 0), (3, 3), 'bad', dash='7 5', sw=2.2)
    for r in ((0, 0), (3, 3)):
        q.dot(r, style='bad', r=8)
    s.brace(q.x, q.x + q.w, q.y + q.h + 12, '邊長 3', color=C.V, fs=15)
    s.label(q.at(1.62, 0)[0], q.at(0, 1.3)[1], '對角線約 4.2', fs=16, fill=C.R, anchor='start', fw=600)
    s.label(q.x + q.w / 2, q.y + q.h + 66, '比最小距離 5 還近，矛盾', fs=15, fill=C.R, fw=600)
    return s


def run():
    s = Scene('範例的四個點依 x 掃描：(1, 2) 與 (2, 1) 的距離平方是 2，之後 d 是 2，(4, 4) 沒有點要比較，(6, 3) 只與 (4, 4) 比較，答案是 2')
    p = s.plane(40, 40, 0, 7, 0, 7, unit=44, origin='O')
    zone = p.poly([(0, 0), (1, 0), (1, 7), (0, 7)], 'soft', op=0.75, sw=1.6).hide()
    act = _Active(s, p, 416, h=30)
    link = p.seg((0, 0), (1, 1), 'warm', sw=3).hide()
    line = p.vline(0, 'warm', over=8)
    line.set(sw=1.8, op=0)
    dots = {q: p.dot(q, _name(q), side={(1, 2): 'n', (6, 3): 'e'}.get(q, 'ne'), style='open', r=6) for q in PTS}
    first = dots[1, 2].t  # 掃描線停在這一點時，標籤放在線的右邊，之後才移到點的上方
    first.set(x=8, y=-13, text_anchor='start')
    x0 = 526
    vm = s.var(x0, 58, 'Min', '無', w=62, h=36, namew=44, style='plain')
    vd = s.var(x0, 108, 'd', '無', w=62, h=36, namew=44, style='plain')
    s.label(x0 + 116, 76, '距離平方', fs=13, fill=C.MUTED, anchor='start')
    why = s.label(x0, 176, '', fs=15, fill=C.INK3, anchor='start', fw=600, op=0)
    calc = s.mono(x0, 202, '', fs=15, fill=C.INK3, anchor='start', fw=600, op=0)
    s.step('空心的點還沒處理。掃描線會由左往右停在每個點上。右邊的 `active` 存放處理過、還留著的點，高度與 y 座標對齊，所以由下到上就是依 y 由小到大。')
    cell = {}
    text = {
        (1, 2): ['掃描線停在 (1, 2)。`active` 是空的，沒有點可以比較，直接把 (1, 2) 加入 `active`。'],
        (2, 1): ['停在 (2, 1)。還沒有任何距離，左邊整片都要檢查。與 (1, 2) 的 x 差、y 差都是 1，距離平方是 1 + 1 = 2，`Min` 變成 2。'],
        (4, 4): ['(2, 1) 加入 `active`，掃描線停在 (4, 4)。√2 約 1.41，取整數再加 1，得到 d = 2。(1, 2) 的 x 差是 3，超過 2，從 `active` 移除。',
                 '(2, 1) 的 x 差恰好是 2，仍然留在 `active`。但是要檢查的 y 只有 4 - 2 = 2 到 4 + 2 = 6，橙框內沒有點，不必比較。'],
        (6, 3): ['(4, 4) 加入 `active`，掃描線停在 (6, 3)，d 仍是 2。(2, 1) 的 x 差是 4，超過 2，從 `active` 移除。',
                 '要檢查的 y 是 3 - 2 = 1 到 3 + 2 = 5，橙框內只有 (4, 4)。x 差 2、y 差 1，距離平方是 4 + 1 = 5，比 2 大，`Min` 不變。'],
    }

    def join(q):
        """把 q 加入 active：格子由平面上的位置移到右邊。"""
        c = act.cell(q, 'pale')
        x, y = c.x, c.y
        c.move(p.at(*q)[0] - act.w / 2, y).hide()
        s.phase(30)
        c.show()
        c.move(x, y)
        cell[q] = c
        dots[q].style('soft')
        dots[q].t.set(fill=C.INK3)
        s.phase(620)

    def clear():
        for v in (zone, act.range, link, why, calc):
            v.hide()
        for u, c in cell.items():
            c.style('pale')
            dots[u].style('soft')
            dots[u].t.set(fill=C.INK3)
        for v in (vm, vd):
            v.set(style='plain')

    for k, r in enumerate(RUN):
        q, d = r['q'], r['d']
        cap = text[q]
        clear()
        if k >= 2:
            join(PTS[k - 1])  # 上一個點比較完才加入 active
        for u in PTS[:k]:
            if u in r['rest'] + r['gone']:
                dots[u].style('soft')
                dots[u].t.set(fill=C.INK3)
            else:
                dots[u].style('dim')
        line.at(q[0]).show()
        if k == 1:
            first.set(x=0, y=-16, text_anchor='middle')
        dots[q].style('on')
        s.phase(620)
        if k == 0:
            join(q)
        if k == 1:
            zone.at([(0, 0), (q[0], 0), (q[0], 7), (0, 7)]).show()
            act.frame(0, 7, 6)
            s.phase(620)
        if k >= 2:
            # x 方向：只留下 x 差不超過 d 的點
            assert d == 2 and len(r['gone']) == 1
            vd.set(d, 'soft')
            zone.at([(q[0] - d, 0), (q[0], 0), (q[0], 7), (q[0] - d, 7)]).show()
            s.phase(620)
            u = r['gone'][0]
            dots[u].style('bad')
            cell[u].style('bad')
            why.set(text=f'x 差 {q[0]} - {u[0]} = {q[0] - u[0]} > {d}', fill=C.R).show()
            s.phase(760)
            cell.pop(u).hide()
            assert set(cell) == set(r['rest'])
            s.step(cap[0])
            dots[u].style('dim')
            why.hide()
            # y 方向：只檢查 y 差不超過 d 的點
            lo, hi = q[1] - d, q[1] + d
            zone.at([(q[0] - d, lo), (q[0], lo), (q[0], hi), (q[0] - d, hi)])
            act.frame(lo, hi)
            s.phase(620)
        assert len(r['check']) <= 1
        for u in r['check']:
            dx, dy = abs(q[0] - u[0]), abs(q[1] - u[1])
            better = _dist2(q, u) < r['old']
            link.at(u, q).style('ok' if better else 'warm').show()
            link.p.set(sw=3)
            cell[u].style('warm')
            dots[u].style('warm')
            why.set(text=f'x 差 {dx}、y 差 {dy}', fill=C.INK3).show()
            calc.set(text=f'{dx}² + {dy}² = {_dist2(q, u)}', fill=C.G if better else C.O).show()
            s.phase(620)
            vm.set(r['Min'], 'ok' if better else 'plain')
        s.step(cap[-1])
    a, b = PTS[0], PTS[1]
    assert _dist2(a, b) == ANS
    clear()
    join(PTS[-1])
    line.hide()
    for q in PTS:
        dots[q].style('ok' if q in (a, b) else 'ink')
    link.at(a, b).style('ok').show()
    link.p.set(sw=3)
    vm.set(ANS, 'okfill')
    s.step('(6, 3) 也加入之後，四個點都處理完。`Min` 是 2，由綠色的 (1, 2) 與 (2, 1) 得到，與範例的輸出相同。')
    return s
