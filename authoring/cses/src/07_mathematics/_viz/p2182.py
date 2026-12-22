from viz import *


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


assert (len(divisors(12)), sum(divisors(12)), math.prod(divisors(12))) == (6, 28, 1728)


def grow():
    s = Scene('從 1 開始加入 2 的 2 次方，因數由 1 個複製成 1、2、4；再加入 3 的 1 次方，整列複製成兩份，第二份各乘 3 成為 3、6、12，同時更新因數個數、總和、乘積')
    gx, gy, px, py, w, h = 52, 86, 84, 66, 72, 48
    X, Y = (lambda c: gx + c * px), (lambda r: gy + r * py)
    m = s.mono(gx, 14, 'm = 1', fs=19, fw=700, anchor='start')
    s.label(gx + 112, 14, '依序加入', fs=14, fill=C.MUTED, anchor='start')
    pill = [s.cell(gx + 178 + q * 50, 0, 42, 28, t, 'plain', 17, 8) for q, t in enumerate((f'2{sup(2)}', f'3{sup(1)}'))]
    box = {(0, 0): s.cell(X(0), Y(0), w, h, 1, 'plain', 21)}
    # 右側的三個答案
    rx, val, how = 384, [], []
    for q, name in enumerate(('個數', '總和', '乘積')):
        y = Y(0) - 12 + q * 58
        s.label(rx, y + 21, name, fs=16, anchor='start', fw=600)
        val.append(s.cell(rx + 46, y, 78, 42, 1, 'plain', 20))
        how.append(s.mono(rx + 136, y + 21, '', fs=16, fill=C.INK3, anchor='start'))
    s.step('從 m = 1 開始。它只有 1 這個因數，所以個數、總和、乘積都是 1。接下來依序加入 2^2 與 3^1，橙色是每次新產生的因數。')

    def put(q, v, text):
        val[q].text(v).style('soft')
        how[q].set(text=text)
        s.phase(380)

    # 加入 2^2
    pill[0].style('warm')
    s.phase(420)
    top = [s.mono(X(c) + w / 2, Y(0) - 16, f'× {2 ** c}', fs=16, fill=C.O, fw=700) for c in range(3)]
    s.phase(420)
    for c in (1, 2):
        box[0, c] = s.cell(X(0), Y(0), w, h, 1, 'warm', 21).hide()
    s.phase(30)
    for c in (1, 2):
        box[0, c].show()
    s.phase(60)
    for c in (1, 2):
        box[0, c].move(X(c))
    s.phase(560)
    for c in (1, 2):
        box[0, c].text(2 ** c)
    s.step('加入 2^2：2 的次方可以選 0、1、2，所以把原有的因數複製成 3 份，分別乘上 1、2、4。')
    a = [2 ** c for c in range(3)]
    assert a == divisors(4)
    m.set(text='m = 4')
    put(0, 3, '= 1 × 3')
    put(1, sum(a), '= 1 × (1 + 2 + 4)')
    put(2, math.prod(a), '= 1 × 2 × 4')
    s.step('現在 m = 4，因數是 1、2、4。個數變成 3 倍，總和變成 1 + 2 + 4 = 7 倍，乘積是 1 × 2 × 4 = 8。')

    # 加入 3^1
    pill[0].style('ok')
    pill[1].style('warm')
    for t in top:
        t.hide()
    for c in range(3):
        box[0, c].style('plain')
    for q in range(3):
        val[q].style('plain')
        how[q].set(text='')
    s.phase(420)
    for r in range(2):
        s.mono(X(0) - 12, Y(r) + h / 2, f'× {3 ** r}', fs=16, fill=C.O, fw=700, anchor='end')
    s.phase(420)
    for c in range(3):
        box[1, c] = s.cell(X(c), Y(0), w, h, a[c], 'warm', 21).hide()
    s.phase(30)
    for c in range(3):
        box[1, c].show()
    s.phase(60)
    for c in range(3):
        box[1, c].move(y=Y(1))
    s.phase(560)
    for c in range(3):
        box[1, c].text(a[c] * 3)
    assert sorted(a + [x * 3 for x in a]) == divisors(12)
    s.step('加入 3^1：3 的次方可以選 0 或 1，所以把 1、2、4 複製成 2 份，上排乘 1 不變，下排乘 3 成為 3、6、12。三個答案接著逐一更新。')

    put(0, 6, '= 3 × 2')
    s.step('個數：每排有 3 個，共 2 排，所以是 3 × 2 = 6。這 6 個數恰好是 12 的所有因數。')
    val[0].style('ok')
    sums = []
    for r in range(2):
        line = [box[r, c] for c in range(3)]
        old = [c.st for c in line]
        for c in line:
            c.style('soft')
        s.phase(320)
        sums.append(s.cell(X(3) - 2, Y(r) + 5, 52, h - 10, sum(a) * 3 ** r, 'soft', 18))
        s.phase(420)
        for c, st in zip(line, old):
            c.style(st)
    put(1, 28, '= 7 × (1 + 3)')
    assert sum(a) * (1 + 3) == 28
    s.step('總和：上排是 7。下排的每個數都是上排的 3 倍，總和也是 3 倍，是 21。合計 7 × (1 + 3) = 28。')
    val[1].style('ok')
    for c in sums:
        c.hide()
    three = []
    for c in range(3):
        box[0, c].resize(w=40).style('teal')
        box[1, c].resize(w=40).style('teal').text(a[c])
        three.append(s.cell(X(c) + 42, Y(1), 30, h, 3, 'warm', 21))
    s.phase(700)
    for r in range(2):
        sums.append(s.cell(X(3) - 2, Y(r) + 5, 52, h - 10, 8, 'tealfill', 18))
        s.phase(300)
    val[2].text('').style('soft')
    how[2].set(text=f'= 8{sup(2)} × ?')
    s.step('乘積：把每個因數拆成舊的因數（青）與新乘上的 3（橙）。青色在每一排相乘都是 1 × 2 × 4 = 8，兩排合計 8^2 = 64。')
    for c in three:
        c.style('warmfill')
        s.phase(260)
    assert 8 ** 2 * 3 ** 3 == 1728
    how[2].set(text=f'= 8{sup(2)} × 3{sup(3)}')
    s.phase(300)
    val[2].text(1728)
    s.step('橙色的 3 只出現在下排，共 3 個，相乘是 3^3 = 27。因數乘積是 64 × 27 = 1728。')
    pill[1].style('ok')
    m.set(text='m = 12')
    for c in sums + three:
        c.hide()
    for r in range(2):
        for c in range(3):
            box[r, c].resize(w=w).text(a[c] * 3 ** r).style('ok')
    for v in val:
        v.style('okfill')
    s.step('兩個質因數都已加入，m = 12。三個答案是 6、28、1728，與範例輸出相同。')
    return s


def part():
    a, k, x = divisors(4), 3, 5
    c, P = len(a), math.prod(a)
    new = [d * x ** j for j in range(k + 1) for d in a]
    assert sorted(new) == divisors(500) and (c, P) == (3, 8)
    ex = [j * c for j in range(k + 1)]
    assert sum(ex) == k * (k + 1) // 2 * c == 18 and math.prod(new) == P ** (k + 1) * x ** sum(ex)
    s = Scene('m = 4 加入 5 的 3 次方，因數 1、2、4 複製成 4 份。每份的青色部分相乘都是 8，共 8 的 4 次方；橙色部分的 5 依序有 0、3、6、9 個，共 18 個')
    x0, y0, px, py, h = 104, 44, 96, 54, 42
    tx, ox = 480, 632
    s.label(tx, 20, '青色相乘', fs=15, fill=C.T, fw=600)
    s.label(ox, 20, '橙色 5 的個數', fs=15, fill=C.O, fw=600)
    for j in range(k + 1):
        y = y0 + j * py
        s.label(x0 - 16, y + h / 2, f'第 {j} 份', fs=15, fill=C.INK3, anchor='end')
        for q, d in enumerate(a):
            s.cell(x0 + q * px, y, 40, h, d, 'teal', 20)
            s.cell(x0 + q * px + 42, y, 40, h, f'{x}{sup(j)}', 'warm', 19)
        s.mono(tx, y + h / 2, f'1 × 2 × 4 = {P}', fs=16, fill=C.T)
        s.mono(ox, y + h / 2, f'{j} × {c} = {ex[j]}', fs=16, fill=C.O)
    low = y0 + (k + 1) * py
    s.brace(x0, x0 + 2 * px + 82, low - 6, f'每一份都有 c = {c} 個因數', fs=15)
    s.line(tx - 66, low - 2, ox + 54, low - 2, stroke=C.LINE2, sw=1.6)
    s.cell(tx - 50, low + 9, 100, 38, f'{P}{sup(k + 1)}', 'tealfill', 19)
    s.cell(ox - 50, low + 9, 100, 38, sum(ex), 'warmfill', 19)
    s.mono((tx + ox) / 2, low + 72, f'新的乘積 = {P}{sup(k + 1)} × {x}{sup(sum(ex))}', fs=17, fw=700)
    return s


def pair():
    s = Scene('12 的 6 個因數兩兩配對，1 與 12、2 與 6、3 與 4 相乘都是 12；36 有 9 個因數，配成四對之後 6 落單')
    size, gap, x0 = 46, 12, 86
    for row, n in enumerate((12, 36)):
        ds = divisors(n)
        y = 64 + row * 154
        s.mono(x0 - 22, y + size / 2, f'{n}', fs=20, fw=700, anchor='end')
        cx = lambda q: x0 + q * (size + gap) + size / 2
        for q in range(len(ds) // 2):
            p = len(ds) - 1 - q
            assert ds[q] * ds[p] == n
            r = 16 + 13 * (len(ds) // 2 - 1 - q)
            a, b = cx(q), cx(p)
            s.path(f'M{num(a)} {y - 5} V{num(y - r)} H{num(b)} V{y - 5}', stroke=C.G, sw=2, join='round')
        for q, d in enumerate(ds):
            alone = d * d == n
            s.cell(x0 + q * (size + gap), y, size, size, d, 'bad' if alone else 'ok', 19)
            if alone:
                s.label(cx(q), y + size + 16, '落單', fs=15, fill=C.R, fw=600)
        s.label(x0, y + size + 16, f'{len(ds) // 2} 對，每對相乘都是 {n}', fs=15, fill=C.G, anchor='start', fw=600)
    assert [d for d in divisors(36) if d * d == 36] == [6]
    return s
