from viz import *

MOD = 10 ** 9 + 7


def ring():
    p, a, E = 11, 2, 4 ** 2
    L = p - 1
    val = [pow(a, i, p) for i in range(L)]
    assert val[0] == 1 and len(set(val)) == L and pow(a, L, p) == 1
    good, bad = E % L, E % p
    assert (E, good, bad) == (16, 6, 5) and pow(a, E, p) == val[good] == 9 != val[bad]
    s = Scene('2 的次方除以 11 的餘數排成一圈，走 10 步回到 1；走 16 步與走 16 mod 10 = 6 步都停在 9，走 16 mod 11 = 5 步則停在 10')
    cx, cy, R, r = 150, 158, 104, 22
    at = lambda i, d=0: (cx + (R + d) * math.sin(2 * math.pi * i / L), cy - (R + d) * math.cos(2 * math.pi * i / L))
    s.circle(cx, cy, R, fill='none', stroke=C.LINE2, sw=2)
    node = []
    for i, v in enumerate(val):
        x, y = at(i)
        node.append(s.cell(x - r, y - r, 2 * r, 2 * r, v, 'plain', 19, r))
        x, y = at(i, 42)
        s.mono(x, y, i, fs=14, fill=C.MUTED)
    s.label(cx, cy - 34, '每步乘 2', fs=14, fill=C.MUTED)
    s.label(cx, cy - 14, '再取餘數', fs=14, fill=C.MUTED)
    cnt = s.label(cx, cy + 20, '走了 0 步', fs=17, fill=C.V, fw=700)
    tok = s.g(*at(0))
    ringc = tok.circle(0, 0, r + 5, fill='none', stroke=C.V, sw=3.4)
    x0, u, h = 336, 21, 32
    X = lambda k: x0 + k * u
    rows = [44, 138, 232]
    s.label(x0, rows[0] - 16, f'走 {E} 步', fs=15, fw=700, anchor='start')
    s.rect(x0, rows[0], E * u, h, fill='none', stroke=C.LINE2, sw=1.6, rx=4, dash='5 4')
    s.step(f'圓圈內是 2 的次方除以 11 的餘數，外側的小數字是次方，紫色外圈是目前的位置。從 1 出發，每走一步乘以 2 再取餘數。要求 2^{E}，就是走 {E} 步。')

    def walk(n, start=0, seg=None, base=None):
        """已走 start 步，再走 n 步；橫條 seg 從第 base 步的位置開始變長。"""
        base = start if base is None else base
        for q in range(start + 1, start + n + 1):
            tok.move(*at(q % L))
            cnt.set(text=f'走了 {q} 步')
            if seg:
                seg.resize(w=(q - base) * u)
            s.phase(190)

    one = s.cell(X(0), rows[0], 1, h, '', 'soft', 15, 4)
    walk(4, 0, one)
    assert (val[3], val[3] * a, val[3] * a % p) == (8, 16, 5) and val[4] == 5
    node[4].style('soft')
    s.step('走 3 步是 2^3 = 8。第 4 步再乘以 2 得到 16，除以 11 餘 5，所以停在 5。其他圓圈的數字也是這樣算出來的。')
    node[4].style('plain')
    walk(L - 4, 4, one, 0)
    one.text('一整圈 10 步').style('dim')
    one.t.set(fill=C.MUTED)
    node[0].style('on')
    s.step(f'走到第 {L} 步繞完一圈，回到 1，因為 2^{L} 除以 11 餘 1。繼續往前走，餘數會照同樣的順序重複。')
    node[0].style('plain')
    two = s.cell(X(L), rows[0], 1, h, '', 'soft', 15, 4)
    walk(E - L, L, two)
    two.text(f'{good} 步').style('ok')
    node[good].style('okfill')
    ringc.set(stroke=C.G)
    s.step(f'還剩 {E} - {L} = {good} 步，停在 {val[good]}。所以 2^{E} 除以 11 餘 {val[good]}。')
    tok.move(*at(0))
    ringc.set(stroke=C.V)
    node[good].style('plain')
    cnt.set(text='走了 0 步')
    s.label(x0, rows[1] - 16, f'只走 {E} mod {L} = {good} 步', fs=15, fw=700, anchor='start')
    s.phase(420)
    s.cell(X(0), rows[1], L * u - 3, h, '省略 10 步，恰好一圈', 'ghost', 14, 4).t.set(fill=C.MUTED)
    q = s.cell(X(L), rows[1], 1, h, '', 'soft', 15, 4)
    walk(good, 0, q)
    q.text(f'{good} 步').style('ok')
    s.mark(X(E) + 20, rows[1] + h / 2, True, r=11)
    node[good].style('okfill')
    ringc.set(stroke=C.G)
    s.step(f'整圈不影響最後停在哪裡。把 {E} 對 {L} 取模，只走 {good} 步，也停在同一格。')
    tok.move(*at(0))
    ringc.set(stroke=C.R)
    cnt.set(text='走了 0 步')
    s.label(x0, rows[2] - 16, f'誤用 11：只走 {E} mod {p} = {bad} 步', fs=15, fw=700, anchor='start', fill=C.R)
    s.phase(420)
    s.cell(X(0), rows[2], p * u - 3, h, '省略 11 步，不是整圈', 'ghost', 14, 4).t.set(fill=C.R)
    q = s.cell(X(p), rows[2], 1, h, '', 'bad', 15, 4)
    walk(bad, 0, q)
    q.text(f'{bad} 步')
    s.mark(X(E) + 20, rows[2] + h / 2, False, r=11)
    node[bad].style('badfill')
    s.step(f'若誤把 {E} 對 11 取模，只會走 {bad} 步，停在 {val[bad]}，不是正確的 {val[good]}。一圈是 {L} 步，不是 11 步。')
    return s


def run():
    a, b, c = 3, 4, 5
    e = pow(b, c, MOD - 1)
    ans = pow(a, e, MOD)
    assert e == b ** c == 1024 and ans == 763327764
    s = Scene('分兩次快速冪計算 3 的 4 的 5 次方：先算出內層 4 的 5 次方是 1024，它就是外層虛線框的長度，再把 3 的次方湊到 1024')
    x0, h = 104, 30

    def lane(y, title, bits, size):
        s.label(18, y, title, fs=15, fw=700, anchor='start')
        s.mono(x0 - 14, y + 34, '指數', fs=14, fill=C.MUTED, anchor='end')
        cs = s.cells(x0, y + 20, [''] * len(bits), size=size, gap=5, h=28, fs=16)
        s.mono(x0 - 14, y + 74, 'a', fs=16, fill=C.MUTED, anchor='end')
        s.mono(x0 - 14, y + 116, 'result', fs=16, fill=C.MUTED, anchor='end')
        return cs

    # 內層：4 的 5 次方，每一次方長 30
    U, y1 = 30, 14
    bit1 = f'{c:b}'
    c1 = lane(y1, '內層：4 的 5 次方，對 p - 1 取模', bit1, 34)
    for q, ch in zip(c1, bit1):
        q.text(ch)
    a1 = s.cell(x0, y1 + 59, U, h, 1, 'pale', 15, 3)
    v1 = s.mono(x0 + 5 * U + 20, y1 + 74, '4¹ = 4', fs=16, anchor='start', fill=C.INK3)
    s.rect(x0, y1 + 101, c * U, h, fill='none', stroke=C.LINE2, sw=1.6, rx=3, dash='5 4')
    r1 = s.mono(x0 + 5 * U + 20, y1 + 116, '4⁰ = 1', fs=16, anchor='start', fill=C.INK3)
    s.line(18, 164, 660, 164, stroke=C.LINE, dash='4 5')
    # 外層：3 的 e 次方，每一次方長 0.5
    V, y2 = 0.5, 192
    bit2 = f'{e:b}'
    c2 = lane(y2, '外層：3 的 e 次方，對 p 取模', bit2, 28)
    a2 = s.cell(x0, y2 + 59, 2, h, '', 'pale', 15, 1)
    v2 = s.mono(x0 + 18, y2 + 74, '3¹ = 3', fs=16, anchor='start', fill=C.INK3)
    wait = s.label(x0, y2 + 116, 'e 是多少，要等內層算完才知道', fs=14, fill=C.MUTED, anchor='start')
    s.step('範例第三筆是 3^(4^5)。橫條的長度與橫條內的數字都是次方，紫色是目前的 `a`，綠色是接到 `result` 的部分。先算上半部的內層 4^5，虛線框的長度是 5；外層要湊到多長，等內層算完才知道。')
    # 內層的三輪
    got, x, res, pw = 0, 1, 1, b
    for i, ch in enumerate(reversed(bit1)):
        c1[len(bit1) - 1 - i].style('on')
        s.phase(360)
        if ch == '1':
            seg = s.cell(x0, y1 + 59, x * U, h, x, 'okfill', 15, 3).hide()
            s.phase(30)
            seg.show()
            s.phase(120)
            seg.move(x0 + got * U, y1 + 101)
            s.phase(520)
            seg.style('ok')
            got += x
            res *= pw
            r1.set(text=f'4{sup(got)} = {res}')
        c1[len(bit1) - 1 - i].style('ok' if ch == '1' else 'dim')
        if i < len(bit1) - 1:
            x, pw = x * 2, pw * pw
            a1.resize(w=x * U).text(x)
            v1.set(text=f'4{sup(x)} = {pw}')
        s.phase(420)
    assert got == c and res == e
    a1.style('dim')
    s.step('內層的指數 5 寫成二進位是 101，所以把 4^1 與 4^4 接到 `result`，虛線框填滿，得到 4^5 = 1024。')
    r1.set(text=f'4⁵ = {res} → e', fill=C.G)
    wait.hide()
    frame = s.rect(x0, y2 + 101, e * V, h, fill='none', stroke=C.LINE2, sw=1.6, rx=3, dash='5 4', op=0)
    fl = s.mono(x0 + 5 * U + 20 + 5 * 9.6, y1 + 116, e, fs=16, fill=C.G, anchor='start', fw=700).hide()
    s.phase(420)
    fl.show()
    s.phase(40)
    fl.set(x=x0 + e * V + 12, y=y2 + 116)
    s.phase(620)
    frame.show()
    for q, ch in zip(c2, bit2):
        q.text(ch)
    s.step('1024 小於 p - 1，取模之後不變，所以 e = 1024。內層算出的數字就是外層虛線框的長度：接下來要把 3 的次方湊到 1024。')
    x, pw = 1, a

    def double(n, k0):
        nonlocal x, pw
        for i in range(k0, k0 + n):
            q = c2[len(bit2) - 1 - i]
            q.style('on')
            s.phase(200)
            assert bit2[len(bit2) - 1 - i] == '0'
            q.style('dim')
            x, pw = x * 2, pw * pw % MOD
            a2.resize(w=max(2, x * V)).text(x if x >= 64 else '')
            if x < 512:
                v2.set(text=f'3{sup(x)} % p = {pw}' if a ** x >= MOD else f'3{sup(x)} = {pw}', x=x0 + max(18, x * V + 16))
            else:
                v2.set(text='')
            s.phase(330)

    double(4, 0)
    s.step('1024 的二進位由最右邊的最低位開始看。前 4 個位元都是 0，不接到 `result`，只有 `a` 每一輪自乘，次方每次加倍，由 1 變成 16。')
    double(6, 4)
    assert x == e and pw == ans
    s.step('接下來 6 個位元也是 0，`a` 繼續自乘，成為 3 的 1024 次方。')
    c2[0].style('on')
    s.phase(360)
    seg = s.cell(x0, y2 + 59, e * V, h, e, 'okfill', 15, 3).hide()
    s.phase(30)
    seg.show()
    s.phase(120)
    seg.move(x0, y2 + 101)
    s.phase(520)
    c2[0].style('ok')
    a2.style('dim')
    s.mono(x0, y2 + 150, f'3 的 1024 次方 % p = {ans}', fs=17, anchor='start', fill=C.G, fw=700)
    s.step(f'最高位是 1，把 `a` 接到 `result`，虛線框恰好填滿。答案是 {ans}，與範例的輸出相同。')
    return s


def zero():
    s = Scene('a = 0 時比較正確答案與程式的結果：指數是 0 時兩者都是 1，指數是 p - 1 的正倍數時正確答案為 0 而程式算出 1，其餘都是 0')
    cols = ['0', '1', '2', '…', 'p - 2', 'p - 1', 'p', '…']
    right = ['1', '0', '0', '…', '0', '0', '0', '…']
    e = ['0', '1', '2', '…', 'p - 2', '0', '1', '…']
    prog = ['1', '0', '0', '…', '0', '1', '0', '…']
    # 以小的質數核對每一欄
    for p in (11, 13):
        for E, q in ((0, 0), (1, 1), (2, 2), (p - 2, 4), (p - 1, 5), (p, 6)):
            assert str(int(E == 0)) == right[q] and str(int(E % (p - 1) == 0)) == prog[q]
    x0, h, g = 152, 40, 11
    wide = [54, 54, 54, 30, 70, 70, 70, 30]
    ys = [14, 62, 138, 186]
    names = [('原本的指數', ''), ('正確答案', '0 的這個次方'), ('取模後的指數 e', ''), ('程式的結果', '0 的這個次方')]
    for (nm, t), y in zip(names, ys):
        s.label(x0 - 14, y + h / 2 - (9 if t else 0), nm, fs=15, anchor='end', fw=600)
        if t:
            s.label(x0 - 14, y + h / 2 + 11, t, fs=13, anchor='end', fill=C.MUTED)
    x = x0
    for q, w in enumerate(wide):
        same = right[q] == prog[q]
        for row, (vals, y) in enumerate(zip((cols, right, e, prog), ys)):
            if vals[q] == '…':
                s.mono(x + w / 2, y + h / 2, '…', fs=18, fill=C.MUTED)
                continue
            st = 'plain' if row in (0, 2) else ('ok' if same else 'badfill' if row == 3 else 'bad')
            s.cell(x, y, w, h, vals[q], st, 17)
        if q in (0, 5):
            s.mark(x + w / 2 - 20, 250, same, r=10)
            s.label(x + w / 2 - 4, 250, '相同' if same else '不同', fs=14, fill=C.G if same else C.R, fw=600, anchor='start')
        if not same:
            s.rect(x - 5.5, 6, w + 11, 228, fill='none', stroke=C.R, sw=2.2, rx=9, dash='6 4')
        x += w + g
    return s
