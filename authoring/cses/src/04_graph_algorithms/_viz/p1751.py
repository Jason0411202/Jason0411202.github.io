from viz import *

SAMPLE = [2, 4, 3, 1, 4]
OWN = [2, 3, 4, 5, 6, 3, 8, 2]
R = 22        # 星球的半徑
RING = 27     # 橙圈的半徑，只比星球大一點，不會碰到旁邊的文字


def _solve(t):
    """與 AC 程式相同。回傳答案，以及每次出發的 (path, 停下的星球, 停下時的狀態, start)。"""
    n = len(t)
    t = [0] + t
    ans, state, log = [0] * (n + 1), [0] * (n + 1), []
    for s in range(1, n + 1):
        if state[s]:
            continue
        path, v = [], s
        while state[v] == 0:
            state[v] = 1
            path.append(v)
            v = t[v]
        start = path.index(v) if state[v] == 1 else None
        log.append((list(path), v, state[v], start))
        if start is not None:
            for u in path[start:]:
                ans[u], state[u] = len(path) - start, 2
            path = path[:start]
        for u in path[::-1]:
            ans[u], state[u] = ans[t[u]] + 1, 2
    return ans[1:], log


def _walk(t, s):
    """逐步模擬：從 s 出發依序走到的星球，最後一顆是第一次重複的星球。"""
    seq = [s]
    while True:
        v = t[seq[-1] - 1]
        seq.append(v)
        if v in seq[:-1]:
            return seq


ANS, LOG = _solve(SAMPLE)
ANS2, LOG2 = _solve(OWN)
assert ANS == [3, 3, 1, 3, 4] == [len(_walk(SAMPLE, s)) - 1 for s in range(1, 6)]
assert ANS2 == [len(_walk(OWN, s)) - 1 for s in range(1, 9)]


def walk():
    """環外的星球比下一顆星球多傳送一次。"""
    a, b = _walk(SAMPLE, 5), _walk(SAMPLE, 4)
    assert a == [5, 4, 1, 2, 4] and a[1:] == b
    s = Scene('範例中從星球 5 出發依序走到 4、1、2、4，共 4 次傳送；從星球 4 出發依序走到 1、2、4，共 3 次。去掉第一次傳送之後，兩者的走法完全相同')
    w, gap = 50, 46
    X = lambda i: 130 + i * (w + gap) if i else 100
    s.rect(X(1) - 14, 8, X(4) + w - X(1) + 28, 178, fill='none', stroke=C.T, sw=1.8, rx=16, dash='7 5')
    s.label((X(1) + X(4) + w) / 2, 205, '從星球 4 開始，兩列的走法完全相同', fs=16, fill=C.T, fw=600)
    for seq, y, first in ((a, 40, 0), (b, 122, 1)):
        s.label(84, y + 23, f'從 {seq[0]} 出發', fs=16, anchor='end', fw=600)
        for k, v in enumerate(seq):
            i = k + first
            extra = first == 0 and k == 0
            last = k == len(seq) - 1
            s.cell(X(i), y, w, 46, v, 'warm' if extra else 'tealfill' if last or v == 4 else 'teal', fs=20)
            if not last:
                color = C.O if extra else C.T
                s.arrow(X(i) + w + 5, y + 30, X(i + 1) - 6, y + 30, stroke=color, sw=2)
                s.mono(X(i) + w + (gap if i else 48) / 2, y + 12, k + 1, fs=16, fill=color, fw=700)
        s.label(X(4) + w + 32, y + 23, f'{len(seq) - 1} 次', fs=18, anchor='start', fw=700)
    return s


class _Map:
    """函數圖的畫面：星球依狀態換顏色，橙圈是目前走到的星球，旁邊的綠字是答案。"""

    def __init__(self, s, t, pos, side, bend=None):
        self.s, self.t, self.pos, self.cyc = s, [0] + t, pos, set()
        self.g = s.graph(pos, [(i + 1, v) for i, v in enumerate(t)], directed=True, r=R, fs=19, edge='ink', bend=bend)
        d = RING + 12
        at = {'up': (0, -d - 5, 'middle'), 'down': (0, d + 6, 'middle'), 'left': (-d, 0, 'end'), 'right': (d, 0, 'start')}
        self.tag = {}
        for v, k in side.items():
            dx, dy, anchor = at[k]
            self.tag[v] = s.label(pos[v][0] + dx, pos[v][1] + dy, '', fs=17, fill=C.G, anchor=anchor, fw=700)
        self.ring = s.circle(*pos[1], RING, fill='none', stroke=C.O, sw=3.2, op=1)

    def at(self, v):
        self.ring.set(cx=self.pos[v][0], cy=self.pos[v][1]).show()

    def out(self, v, style):
        """從 v 出發的傳送門換顏色；環上的維持綠色。"""
        self.g.edge(v, self.t[v]).style('ok' if v in self.cyc and style == 'ink' else style)

    def enter(self, v):
        self.g[v].style('on')

    def loop(self, vs):
        self.cyc |= set(vs)
        for v in vs:
            self.out(v, 'ink')

    def done(self, v, ans):
        self.g[v].style('okfill')
        self.tag[v].set(text=f'{ans} 次')


LEGEND = [('plain', '還沒走過'), ('on', '在目前的路徑上'), ('okfill', '答案已經算好')]


def run():
    """範例推演：兩個環，再加上接到環上的星球 5。"""
    assert LOG == [([1, 2, 4], 1, 1, 0), ([3], 3, 1, 0), ([5], 4, 2, None)]
    s = Scene('範例的五顆星球：從 1 出發走到 2、4 再回到 1，形成長度 3 的環；3 通往自己，環長是 1；從 5 走到已經算好的 4，答案是 3 + 1 = 4')
    m = _Map(s, SAMPLE, {1: (80, 50), 2: (250, 50), 4: (165, 180), 5: (350, 180), 3: (480, 100)},
             {1: 'left', 2: 'right', 4: 'left', 5: 'right', 3: 'right'}, {(3, 3): 'up'})
    s.mono(88, 261, 'path', fs=17, fill=C.MUTED, anchor='end', fw=600)
    q = s.queue(102, 236, 3, w=48, h=36, fs=18, style='on')
    s.legend(44, 314, LEGEND, fs=15, gap=26)
    s.step('圓圈是星球，箭頭是傳送門。橙圈標示目前走到的星球，下方的 `path` 記錄這次出發走過的星球。從星球 1 開始。')
    path, v, _, start = LOG[0]
    for k, u in enumerate(path):
        m.at(u)
        if k:
            s.phase(480)
        m.enter(u)
        q.push(u)
        s.phase(380) if u != path[-1] else None
    s.step('從 1 出發，沿著傳送門依序走到 2 與 4。走過的星球標成紫色，並依序放進 `path`。')
    m.at(v)
    m.out(path[-1], 'warm')
    s.step('4 的傳送門通往 1。1 是紫色，代表這次出發已經走過它，繞了一圈回到原處。')
    m.loop(path[start:])
    for k, u in enumerate(path):
        m.done(u, ANS[u - 1])
        q[k].style('okfill')
    s.step(f'1 是 `path` 的開頭，所以 1、2、4 全部在環上，以綠線標出。環長是 {len(path) - start}，這三顆星球的答案都是 3。')
    for _ in path:
        q.pop()
    m.at(2)
    s.phase(560)
    path, v, _, start = LOG[1]
    m.at(3)
    m.enter(3)
    q.push(3)
    s.step('依編號找下一顆還沒走過的星球：2 是綠色，略過。接著從 3 出發，把 3 放進 `path`。')
    m.out(3, 'warm')
    s.phase(700)
    m.loop(path[start:])
    m.done(3, ANS[2])
    q[0].style('okfill')
    s.step('3 的傳送門通往自己，馬上又走到紫色的 3。環上只有 3 這一顆，環長是 1，答案是 1。')
    q.pop()
    m.at(4)
    s.phase(560)
    path, v, st, start = LOG[2]
    m.at(5)
    m.enter(5)
    q.push(5)
    s.step('4 是綠色，略過。從 5 出發，把 5 放進 `path`。')
    m.at(v)
    m.out(5, 'warm')
    assert st == 2 and start is None
    s.step('5 的傳送門通往 4。4 是綠色，答案在之前就算好了，所以這次沒有形成新的環，5 不在環上。')
    m.at(5)
    m.out(5, 'on')
    s.phase(480)
    m.done(5, ANS[4])
    q[0].style('okfill')
    s.step(f'5 不在環上，答案是下一顆星球 4 的答案加 1，也就是 {ANS[3]} + 1 = {ANS[4]}。')
    q.pop()
    m.out(5, 'ink')
    m.ring.hide()
    s.step('五顆星球都算好了，依編號輸出 ' + ' '.join(map(str, ANS)) + '，與範例相同。')
    return s


def tail():
    """自訂例子：一條路徑的前段在環外、後段是環，環外的部分由後往前算。"""
    assert LOG2 == [([1, 2, 3, 4, 5, 6], 3, 1, 2), ([7, 8], 2, 2, None)] and ANS2 == [6, 5, 4, 4, 4, 4, 7, 6]
    s = Scene('自訂的八顆星球：從 1 走到 6 再回到 3，環是 3、4、5、6，環長 4；環外的 2 與 1 由後往前算出 5 與 6，之後 8 與 7 接到 2，算出 6 與 7')
    m = _Map(s, OWN, {1: (40, 46), 2: (180, 46), 3: (340, 46), 4: (490, 46), 5: (490, 172), 6: (340, 172), 7: (40, 172), 8: (180, 172)},
             {1: 'up', 2: 'up', 3: 'up', 4: 'up', 5: 'down', 6: 'down', 7: 'down', 8: 'down'})
    path, v, _, start = LOG2[0]
    row = s.arr(90, 254, [''] * len(path), size=48, gap=8, h=40, first=0, style='ghost', fs=19, name='path')
    frame = row.frame(start, len(path) - 1, color=C.G, pad=3).hide()
    note = s.label(row.cx(len(path) - 1) + 40, 274, '', fs=17, fw=700, anchor='start', fill=C.G)
    ptr = row.pointer(start, 'start', color=C.O, fs=16).hide()
    s.legend(34, 368, LEGEND, fs=15, gap=26)

    def clear(ks):
        for k in ks:
            row[k].text('').style('ghost')

    def go(path):
        for k, u in enumerate(path):
            m.at(u)
            s.phase(440)
            m.enter(u)
            row[k].text(u).style('on')
            s.phase(280)

    def back(u, k):
        """由下一顆的答案算出 u 的答案。"""
        assert ANS2[u - 1] == ANS2[OWN[u - 1] - 1] + 1
        m.at(u)
        m.out(u, 'on')
        s.phase(560)
        m.done(u, ANS2[u - 1])
        row[k].style('okfill')

    s.step('自訂的例子，共 8 顆星球。`path` 的格子下方標出它在 `path` 中的位置，從 0 開始。同樣從星球 1 出發。')
    go(path)
    s.step('從 1 出發，沿著傳送門一路走到 6，走過的星球都標成紫色，依序放進 `path`。')
    m.at(v)
    m.out(path[-1], 'warm')
    s.phase(600)
    ptr.show()
    s.step('6 的傳送門通往 3。3 是紫色，在目前的路徑上，所以形成環。3 在 `path` 的位置是 2，這是環的開頭，記為 `start`。')
    m.loop(path[start:])
    frame.show()
    note.set(text=f'環長 {len(path)} - {start} = {len(path) - start}')
    s.phase(800)
    for k in range(start, len(path)):
        m.done(path[k], ANS2[path[k] - 1])
        row[k].style('okfill')
    s.step('`path` 有 6 顆，從位置 2 到結尾都在環上，環長是 6 - 2 = 4。3、4、5、6 的答案都是 4。')
    frame.hide()
    ptr.hide()
    note.set(text='')
    clear(range(start, len(path)))
    s.phase(480)
    back(2, 1)
    s.step('把環上的星球移出 `path`，剩下的 1、2 都在環外。從最後面的 2 開始算：2 的下一顆是 3，答案是 4 + 1 = 5。')
    m.out(2, 'ink')
    back(1, 0)
    s.step('再往前算 1：1 的下一顆是 2，剛剛已經算好，答案是 5 + 1 = 6。')
    m.out(1, 'ink')
    path, v, st, _ = LOG2[1]
    assert st == 2
    clear(range(2))
    go(path)
    m.at(v)
    m.out(8, 'warm')
    s.step('2 到 6 都已算好，略過，改從 7 出發，經過 8 走到 2。2 是綠色，答案已經算好，所以沒有新的環，7 與 8 都在環外。')
    back(8, 1)
    s.step('同樣由後往前算。8 的下一顆是 2，答案是 5 + 1 = 6。')
    m.out(8, 'ink')
    back(7, 0)
    s.step('7 的下一顆是 8，剛剛已經算好，答案是 6 + 1 = 7。')
    m.out(7, 'ink')
    m.ring.hide()
    clear(range(2))
    s.step('全部算好了。綠線環上 4 顆的答案都是環長 4；環外的星球，每離環遠一步，答案就多 1。')
    return s
