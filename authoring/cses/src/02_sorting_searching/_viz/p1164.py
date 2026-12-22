import heapq

from viz import *

G = [(1, 2), (2, 4), (4, 4)]        # 範例的抵達日與離開日


def _assign(guests, ready=lambda leave, a: leave < a):
    """依抵達日分配房間，回傳每位客人的房號。ready 判斷離開日最早的房間是否已經空出。"""
    room, pq = [0] * len(guests), []
    k = 0
    for i in sorted(range(len(guests)), key=lambda i: guests[i][0]):
        a, b = guests[i]
        if pq and ready(pq[0][0], a):
            room[i] = heapq.heappop(pq)[1]
        else:
            k += 1
            room[i] = k
        heapq.heappush(pq, (b, room[i]))
    return room


class _Days:
    """以天為單位的時間表：每一行是一天，橫條蓋住抵達日到離開日的每一天。"""

    def __init__(self, s, x, w, n, y1, y2, fs=14):
        self.s, self.x, self.w, self.n = s, x, w, n
        for d in range(n + 1):
            s.line(self.left(d + 1), y1, self.left(d + 1), y2, stroke=C.PAPER3, sw=1.2)
        for d in range(1, n + 1):
            s.label(self.left(d) + w / 2, y1 - 12, f'第 {d} 天' if w >= 56 else d, fs=fs, fill=C.MUTED, mono=w < 56)

    def left(self, d):
        return self.x + (d - 1) * self.w

    def bar(self, a, b, y, text, style='idle', h=30, fs=15):
        return self.s.cell(self.left(a) + 3, y, (b - a + 1) * self.w - 6, h, text, style, fs=fs, rx=5)

    def column(self, d, y1, y2, fill=C.VL, stroke='none', sw=0):
        return self.s.rect(self.left(d), y1, self.w, y2 - y1, fill=fill, stroke=stroke, sw=sw)


def run():
    s = Scene('範例三位客人依抵達日分配房間：第 2 天房間 1 還有人住，開房間 2；第 4 天房間 1 已經空出，客人 3 沿用房間 1')
    n, w, x0 = 4, 88, 92
    y1, yr = 28, 172
    now = s.rect(x0, y1, w, yr + 104 - y1, fill=C.VL, stroke='none', sw=0).hide()
    t = _Days(s, x0, w, n, y1, yr + 104)
    bars = []
    for i, (a, b) in enumerate(G):
        s.label(14, y1 + 25 + i * 38, f'客人 {i + 1}', fs=15, anchor='start', fw=500)
        s.rect(t.left(a) + 3, y1 + 10 + i * 38, (b - a + 1) * w - 6, 30, fill='none', stroke=C.LINE2, sw=1.2, dash='4 4', rx=5)
    s.line(14, yr - 14, x0 + n * w, yr - 14, stroke=C.LINE2, sw=1.6)
    band, name = {}, {}
    for r in (1, 2):
        y = yr + (r - 1) * 52
        name[r] = s.label(14, y + 23, f'房間 {r}', fs=15, anchor='start', fw=700).hide()
        band[r] = s.rect(x0, y, n * w, 46, fill='none', stroke=C.INK3, sw=1.6, rx=6).hide()
    bars = [t.bar(a, b, y1 + 10 + i * 38, f'客人 {i + 1}') for i, (a, b) in enumerate(G)]
    # 最小堆積：每一項是（離開日，房號），頂端畫在最上面
    hx, hy = 506, 84
    s.label(hx + 66, 16, '最小堆積 pq', fs=15, fw=600)
    s.label(hx + 32, 50, '離開日', fs=14, fill=C.MUTED)
    s.label(hx + 100, 50, '房號', fs=14, fill=C.MUTED)
    s.rect(hx - 8, 64, 148, 112, fill=C.PAPER2, stroke=C.LINE2, sw=1.4, rx=10)
    s.label(hx + 148, hy + 10, '頂端', fs=14, fill=C.MUTED, anchor='start')

    def item(leave, r):
        g = s.g(hx, hy - 12)
        g.a_ = g.cell(0, 0, 64, 44, leave, 'soft', fs=19)
        g.b_ = g.cell(68, 0, 64, 44, r, 'soft', fs=19)
        return g

    def paint(g, style):
        g.a_.style(style)
        g.b_.style(style)

    def settle():
        for q, e in enumerate(sorted(heap)):
            nodes[e].move(hx, hy - 12 + q * 50)

    s.step('每一行是一天，橫條是客人住宿的每一天，包含離開日。依抵達日由早到晚，把橫條往下放進房間，同一間房的橫條不能重疊。'
           '右邊的堆積存放每間房的離開日。')
    heap, nodes, room, k = [], {}, [], 0
    for i, (a, b) in enumerate(G):
        for e in heap:
            paint(nodes[e], 'idle')
        for j in range(i):
            bars[j].style('idle')
        now.set(x=t.left(a), fill=C.VL)
        now.show()
        bars[i].style('soft')
        s.phase(560)
        if heap:
            leave, r = min(heap)
            free = leave < a
            paint(nodes[(leave, r)], 'ok' if free else 'bad')
            held = max(j for j in range(i) if room[j] == r)     # 房間 r 目前的住客
            bars[held].style('ok' if free else 'bad')
            assert G[held][1] == leave
            s.step(f'客人 {i + 1} 在第 {a} 天抵達。頂端的房間 {r} 離開日是 {leave}，'
                   + (f'早於第 {a} 天，房間 {r} 已經空出。' if free else f'沒有早於第 {a} 天，房間 {r} 這一天還有人住。'))
        else:
            free = False
        if free:
            heap.remove((leave, r))
            old = nodes.pop((leave, r))
            bars[held].style('idle')
            old.move(hx + 170)
            old.hide()
            settle()
            s.phase(480)
        else:
            k += 1
            r = k
            band[r].show()
            name[r].show()
            s.phase(420)
        room.append(r)
        bars[i].move(y=yr + (r - 1) * 52 + 8)
        s.phase(620)
        heap.append((b, r))
        nodes[(b, r)] = item(b, r).hide()
        q = sorted(heap).index((b, r))
        nodes[(b, r)].move(hx, hy - 12 + q * 50)
        for e in heap:
            if e != (b, r):
                paint(nodes[e], 'idle')
        settle()
        s.phase(30)
        nodes[(b, r)].show()
        if i == 0:
            s.step(f'客人 1 在第 {a} 天抵達。堆積是空的，沒有房間可以沿用，開房間 1。客人 1 住到第 {b} 天，把離開日 {b} 與房號 1 放入堆積。')
        elif free:
            s.step(f'客人 {i + 1} 沿用房間 {r}，兩條橫條沒有重疊。取出原本的頂端，再放入新的離開日 {b} 與房號 {r}。')
        else:
            for j in range(i):
                bars[j].style('idle')
            s.step(f'離開日最早的房間都還沒空出，只能開房間 {r} 給客人 {i + 1}，並把離開日 {b} 與房號 {r} 放入堆積。')
    assert room == [1, 2, 1] == _assign(G) and k == 2
    now.hide()
    for c in bars:
        c.style('ok')
    for e in heap:
        paint(nodes[e], 'idle')
    s.step(f'三位客人都安排完畢，共開了 {k} 間房。依輸入順序輸出每位客人的房號：{" ".join(map(str, room))}。')
    return s


def proof():
    guests, n = [(1, 6), (2, 5), (4, 8), (5, 9)], 9
    room = _assign(guests)
    k, day = 3, guests[-1][0]
    assert room == [1, 2, 3, 4]                                         # 最後一位客人開了第 4 間房
    assert all(a <= day <= b for a, b in guests)                        # 四位客人這一天都在場
    first = min(range(k), key=lambda i: guests[i][1])
    s = Scene('已有 3 間房，新的客人在第 5 天抵達。三位住客都在第 5 天以前抵達而且還沒離開，連同新客人共 4 人同一天在場，至少需要 4 間房')
    w, x0, y1, rowh = 50, 118, 30, 46
    bottom = y1 + 10 + rowh * 4
    s.rect(x0 + (day - 1) * w, y1, w, bottom - y1, fill=C.OL, stroke='none', sw=0)
    t = _Days(s, x0, w, n, y1, bottom, fs=15)
    s.label(20, y1 - 12, '第幾天', fs=14, fill=C.MUTED, anchor='start')
    for i, (a, b) in enumerate(guests):
        y = y1 + 13 + i * rowh
        s.label(20, y + 16, f'房間 {i + 1}' if i < k else '新的客人', fs=15, fw=600, anchor='start', fill=C.V if i == k else C.INK)
        t.bar(a, b, y, '', 'soft' if i == k else 'plain', h=32)
        if i == first:
            assert guests[i][1] >= day                                  # 離開日最早的都還沒離開，其他房間也一定還沒
            text = f'離開日最早，第 {day} 天仍有人住'
            s.rect(t.left(b + 1) + 6, y + 2, tw(text, 14), 28, fill=C.PAPER, stroke='none', sw=0)
            s.label(t.left(b + 1) + 10, y + 16, text, fs=14, fill=C.INK3, anchor='start')
    # 橙色直行在橫條下層；橫條與第 5 天的交會處另外畫一格並編號，讓人數數得出來
    for i in range(4):
        s.rect(t.left(day) + 2, y1 + 13 + i * rowh + 3, w - 4, 26, fill=C.OL, stroke=C.O, sw=1.6, rx=4)
        s.label(t.left(day) + w / 2, y1 + 13 + i * rowh + 16, i + 1, fs=16, fill=C.O, fw=700, mono=True)
    s.label(t.left(day) + w / 2, bottom + 20, f'第 {day} 天有 {k} + 1 = {k + 1} 人同時在場，至少需要 {k + 1} 間房', fs=16, fill=C.O, fw=700)
    return s


def same():
    s = Scene('寫成小於時客人 2 開新房，共 2 間；寫成小於等於時三位客人都在房間 1，第 2 天與第 4 天各有兩人同房')
    w, y1 = 62, 58
    for q, (op, ready) in enumerate((('<', lambda leave, a: leave < a), ('<=', lambda leave, a: leave <= a))):
        room = _assign(G, ready)
        ok = q == 0
        assert room == ([1, 2, 1] if ok else [1, 1, 1])
        color = C.G if ok else C.R
        x = 20 + q * 356
        s.label(x, 12, '判斷條件寫成', fs=15, fw=700, anchor='start')
        s.mono(x + 100, 12, op, fs=17, fw=700, anchor='start', fill=color)
        x0, h = x + 62, 88
        clash = [d for d in range(1, 5) if any(sum(room[i] == r and a <= d <= b for i, (a, b) in enumerate(G)) > 1 for r in set(room))]
        assert clash == ([] if ok else [2, 4])
        for d in clash:
            s.rect(x0 + (d - 1) * w, y1, w, h, fill=C.RL, stroke='none', sw=0)
        t = _Days(s, x0, w, 4, y1, y1 + h, fs=13)
        for r in sorted(set(room)):
            y = y1 + (r - 1) * 44
            s.label(x, y + (22 if ok else 44), f'房間 {r}', fs=15, anchor='start', fw=600)
        s.rect(x0, y1, 4 * w, 44 if ok else 88, fill='none', stroke=C.INK3, sw=1.6, rx=4)
        if ok:
            s.rect(x0, y1 + 44, 4 * w, 44, fill='none', stroke=C.INK3, sw=1.6, rx=4)
        for i, (a, b) in enumerate(G):
            y = y1 + 8 + ((room[i] - 1) * 44 if ok else (i % 2) * 42)
            t.bar(a, b, y, f'客人 {i + 1}', 'ok' if ok else 'bad', h=28, fs=14)
        s.mark(x + 11, y1 + h + 28, ok, r=11)
        s.label(x + 30, y1 + h + 28, '同一間房的橫條沒有重疊，共 2 間' if ok else '第 2、4 天各有兩人同住一間房', fs=15, anchor='start', fill=color, fw=600)
        if q:
            s.line(x - 22, 6, x - 22, y1 + h + 40, stroke=C.LINE, dash='4 5')
    return s
