from viz import *

N, INP = 5, [2, 3, 1, 5]


def pair():
    s = Scene('把輸入的數移到 1 到 5 中相同的數下方，成對抵消後只剩 4')
    X = lambda i: 110 + i * 78
    la = s.label(20, 45, '1 到 n', fs=15, fill=C.MUTED, anchor='start')
    lb = s.label(20, 135, '輸入', fs=15, fill=C.MUTED, anchor='start')
    up = [s.cell(X(i), 18, 54, 54, i + 1, 'idle', fs=22) for i in range(N)]
    dn = {v: s.cell(X(i), 108, 54, 54, v, 'pale', fs=22) for i, v in enumerate(INP)}
    hole = s.cell(X(3), 108, 54, 54, '', 'ghost')
    hole.r.set(dash='5 4')
    hole.hide()
    res = s.label(X(2) + 27, 196, '', fs=17, fw=700)
    s.step('上排是 1 到 5，下排是輸入的四個數。做法是把這九個數全部 XOR 在一起。')
    for v in INP:
        dn[v].move(X(v - 1))
    hole.show()
    s.step('XOR 的先後順序不影響結果，所以可以重新排列：把輸入的每個數移到相同的數下方。只有 4 的下方是空的。', ms=800)
    for v in sorted(INP):
        up[v - 1].style('on')
        dn[v].style('on')
        s.phase(260)
        dn[v].move(y=63)
        up[v - 1].move(y=63)
        s.phase(300)
        up[v - 1].style('dim').text(0)
        dn[v].style('dim').text(0)
        dn[v].hide()
        s.phase(200)
    s.step('相同的兩個數 XOR 的結果是 0，成對抵消。4 沒有對象，留在原處。')
    up[3].style('okfill').move(y=63)
    hole.hide()
    la.hide()
    lb.hide()
    res.set('0 ^ 0 ^ 0 ^ 4 ^ 0 = 4')
    s.step('任何數 XOR 0 都是自己，所以最後的結果是 4，也就是缺少的數。')
    return s


def _bits(s, x, y, v, size=44, style='idle', fs=20):
    return [s.cell(x + j * (size + 5), y, size, size, (v >> (2 - j)) & 1, style, fs) for j in range(3)]


def flip():
    s = Scene('011 與 101 做兩次 XOR：第一次翻轉成 110，第二次翻轉回 011')
    a, x = 0b011, 0b101
    vals = [a, a ^ x, a ^ x ^ x]
    xs = [20, 280, 540]
    for k, v in enumerate(vals):
        cells = _bits(s, xs[k], 60, v, style='idle' if k != 1 else 'idle')
        for j, c in enumerate(cells):
            if k and (x >> (2 - j)) & 1:
                c.style('warm')
        s.label(xs[k] + 71, 126, ['一開始', '翻轉一次', '翻轉兩次，回到原樣'][k], fs=15, fw=500,
                fill=[C.MUTED, C.O, C.G][k])
    for k in (0, 1):
        m = (xs[k] + 147 + xs[k + 1] - 5) / 2
        s.arrow(xs[k] + 152, 82, xs[k + 1] - 8, 82, stroke=C.O, sw=2)
        s.mono(m, 60, '^ 101', fs=17, fill=C.O, fw=700)
    s.label(350, 22, '101 的第 2 位與第 0 位是 1，所以翻轉這兩位，中間那一位不動', fs=15)
    return s


def bits():
    s = Scene('依序把輸入的四個數與 1 到 5 XOR 進 ans，每個數翻轉它是 1 的那些位元')
    nums = INP + list(range(1, N + 1))
    X = lambda i: 30 + i * 50 + (24 if i >= 4 else 0)
    row = [s.cell(X(i), 40, 42, 42, v, 'idle', fs=18) for i, v in enumerate(nums)]
    s.brace(X(0), X(3) + 42, 34, '輸入的四個數', down=False, fs=14)
    s.brace(X(4), X(8) + 42, 34, '1 到 n', down=False, fs=14)
    s.mono(150, 142, 'x', fs=18, fill=C.O, anchor='end', fw=700)
    s.mono(150, 222, 'ans', fs=18, fill=C.V, anchor='end', fw=700)
    xb = _bits(s, 172, 118, 0, size=48)
    ab = _bits(s, 172, 198, 0, size=48)
    for j in range(3):
        s.label(172 + j * 53 + 24, 262, f'第 {2 - j} 位', fs=13, fill=C.MUTED)
    ar = [s.arrow(196 + j * 53, 170, 196 + j * 53, 194, stroke=C.O, sw=2, op=0) for j in range(3)]
    for c in xb:
        c.style('ghost').text('')
    for c in ab:
        c.style('pale')
    val = s.label(352, 222, '= 0', fs=20, fw=700, anchor='start', mono=True)
    s.step('`ans` 一開始是 0，三個位元都是 0。接著把九個數依序 XOR 進去。')
    ans = 0
    for i, v in enumerate(nums):
        if i:
            row[i - 1].style('dim')
        row[i].style('on')
        old = ans
        ans ^= v
        where = []
        for j in range(3):
            b = (v >> (2 - j)) & 1
            xb[j].style('warm' if b else 'idle').text(b)
            ar[j].show(1 if b else 0)
            ab[j].style('pale')
            if b:
                where.append(f'{2 - j}')
        s.phase()
        for j in range(3):
            if (v >> (2 - j)) & 1:
                ab[j].style('on')
            ab[j].text((ans >> (2 - j)) & 1)
        val.set(f'= {ans}')
        s.step(f'x = {v}，二進位 {v:03b}：翻轉第 {"、".join(where)} 位，`ans` 從 {old:03b} 變成 {ans:03b}。')
    row[-1].style('dim')
    for i, v in enumerate(nums):
        if v == 4:
            row[i].style('okfill')
    for c in xb:
        c.style('ghost').text('')
    for a in ar:
        a.hide()
    for c in ab:
        c.style('ok')
    s.step('1、2、3、5 都出現兩次，同樣的位元翻轉兩次等於沒有翻。只有 4 出現一次，所以 `ans` 剩下 100，也就是 4。')
    return s
