from viz import *

BW, BH, RH = 32, 26, 31


def _row(s, x, y, bits, style='idle'):
    g = s.g(x, y)
    g.c = [g.cell(j * (BW + 2), 0, BW, BH, b, style, fs=15, rx=4) for j, b in enumerate(bits)]
    return g


def mirror():
    s = Scene('由長度 1 的格雷碼 0、1 鏡射出長度 2，再鏡射出長度 3 的格雷碼')
    x0, top = 210, 24
    cur = ['0', '1']
    n = 1
    X = lambda j: x0 - j * (BW + 2)        # 新的位元往左邊長
    Y = lambda i, m: top + i * RH + (16 if i >= m else 0)
    rows = [_row(s, x0, Y(i, 9), b) for i, b in enumerate(cur)]
    t1 = s.label(330, 60, '', fs=16, fw=600, anchor='start', fill=C.V)
    t2 = s.label(330, 60, '', fs=16, fw=600, anchor='start', fill=C.T)
    axis = s.line(110, 0, 300, 0, stroke=C.O, sw=2.4, dash='7 5', op=0)
    s.step('長度 1 的清單只有 0 與 1，相鄰兩個差一個位元，已經是格雷碼。')
    while n < 3:
        m = len(cur)
        ay = top + m * RH + 6
        axis.set(y1=ay, y2=ay)
        s.phase(80)
        axis.show()
        new = []
        for i in range(m):
            src = m - 1 - i
            r = s.g(rows[src].pos[0], rows[src].pos[1], op=0)
            r.c = [r.cell(j * (BW + 2), 0, BW, BH, b, 'teal', fs=15, rx=4) for j, b in enumerate(cur[src])]
            new.append(r)
        s.phase(80)
        for i, r in enumerate(new):
            r.show()
            r.move(y=Y(m + i, m))
            s.phase(330)
        s.step(f'把長度 {n} 的清單倒過來，接在虛線下方。虛線像一面鏡子，上下兩半互相對稱。')
        old = rows
        rows = old + new
        x = X(n)
        pre = []
        for i, r in enumerate(rows):
            c = s.cell(x, r.pos[1], BW, BH, '0' if i < m else '1', 'on' if i < m else 'tealfill', fs=15, rx=4)
            pre.append(c)
        t1.set(text='前半段：照原本的順序，前面加 0', y=top + m * RH / 2 - 2)
        t2.set(text='後半段：倒過來的順序，前面加 1', y=Y(m, m) + m * RH / 2 - 2)
        cur = ['0' + b for b in cur] + ['1' + b for b in reversed(cur)]
        n += 1
        s.step(f'上半段每個字串前面加 0，下半段每個字串前面加 1，得到長度 {n} 的 {len(cur)} 個字串。')
        if n < 3:
            # 合併成下一輪的清單：位元歸位、間隔收合
            for r in rows + pre:
                r.hide()
            axis.hide()
            t1.set(text='')
            t2.set(text='')
            rows = [_row(s, x0 - (n - 1) * (BW + 2), Y(i, 99), b) for i, b in enumerate(cur)]
            s.step('這就是長度 2 的格雷碼，也是範例的輸出：00、01、11、10。接著對它重複同樣的做法。')
            for r in rows:
                for c in r.c:
                    c.style('idle')
    axis.hide()
    for r in rows:
        for c in r.c:
            c.style('idle')
    for c in pre:
        c.style('idle')
    t1.set(text='')
    t2.set(text='')
    grid = [[pre[i]] + list(rows[i].c) for i in range(len(cur))]
    for i in range(1, len(cur)):
        d = [j for j in range(3) if cur[i][j] != cur[i - 1][j]]
        assert len(d) == 1
        grid[i][d[0]].style('okfill')
    s.step('檢查結果：每一列的綠色是與上一列不同的位元，每次都恰好只有一個。')
    return s


def compare():
    s = Scene('直接複製時交界 01 到 10 有兩個位元不同；鏡射後交界 01 到 11 只有一個位元不同')
    for k, (title, code, ok) in enumerate([('直接複製', ['00', '01', '10', '11'], False), ('倒過來（鏡射）', ['00', '01', '11', '10'], True)]):
        x = 60 + k * 340
        s.label(x + 34, 16, title, fs=16, fw=700, fill=C.G if ok else C.R)
        for i, b in enumerate(code):
            y = 40 + i * 34 + (30 if i >= 2 else 0)
            for j, ch in enumerate(b):
                edge = i in (1, 2)
                diff = edge and code[1][j] != code[2][j]
                s.cell(x + j * 36, y, 32, 28, ch, ('okfill' if ok else 'badfill') if diff else 'soft' if i < 2 else 'teal', fs=16)
        my = 40 + 2 * 34 + 12
        s.line(x - 24, my, x + 92, my, stroke=C.O, sw=2.2, dash='7 5')
        s.label(x + 104, my, '兩個位元都改變' if not ok else '只有最前面的位元改變', fs=15, fill=C.G if ok else C.R, anchor='start', fw=500)
    return s
