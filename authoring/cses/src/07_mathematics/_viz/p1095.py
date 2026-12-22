from viz import *

MOD = 10 ** 9 + 7
BASE, EXP = 123, 123


def run():
    s = Scene('以快速冪計算 123 的 123 次方：a 代表的次方每輪加倍，指數的位元是 1 時把它接到 result，最後 result 恰好收集到 123 次方')
    bits = f'{EXP:b}'
    n = len(bits)
    U = 4.5
    x0 = 92
    s.mono(x0 - 14, 30, 'b', fs=17, anchor='end', fill=C.MUTED)
    cs = s.cells(x0, 10, list(bits), size=40, gap=6, fs=19)
    for i, c in enumerate(cs):
        s.mono(c.cx, 64, 2 ** (n - 1 - i), fs=14, fill=C.MUTED)
    s.label(x0 + n * 46 + 10, 64, '每一位代表的次方', fs=13, fill=C.MUTED, anchor='start')
    ya, yr = 104, 178
    s.mono(x0 - 14, ya + 17, 'a', fs=17, anchor='end', fill=C.MUTED)
    s.mono(x0 - 14, yr + 17, 'result', fs=17, anchor='end', fill=C.MUTED)
    bar = s.cell(x0, ya, U, 34, '', 'pale', 15, 3)
    va = s.mono(x0, ya + 48, f'{BASE}{sup(1)} % MOD = {BASE}', fs=16, anchor='start', fill=C.INK3)
    vr = s.mono(x0, yr + 48, f'{BASE}{sup(0)} % MOD = 1', fs=16, anchor='start', fill=C.INK3)
    s.rect(x0, yr, EXP * U, 34, fill='none', stroke=C.LINE2, sw=1.6, rx=3, dash='5 4')
    s.mono(x0 + EXP * U + 10, yr + 17, EXP, fs=15, anchor='start', fill=C.MUTED)
    s.step('要計算 123 的 123 次方。橫條的長度是次方：`a` 一開始是 1 次方，每輪自乘後長度加倍；`result` 要把虛線框填滿到 123 次方。')
    a, r, got, e = BASE, 1, 0, 1
    for k, b in enumerate(reversed(bits), 1):
        c = cs[n - k]
        c.style('on')
        bar.style('soft')
        s.phase(460)
        if b == '1':
            seg = s.cell(x0, ya, e * U, 34, e if e >= 8 else '', 'okfill', 15, 3).hide()
            s.phase(30)
            seg.show()
            s.phase(120)
            seg.move(x0 + got * U, yr)
            s.phase(620)
            seg.style('ok')
            r = r * a % MOD
            got += e
            vr.set(text=f'{BASE}{sup(got)} % MOD = {r}')
        else:
            c.style('dim')
        old = e
        a, e = a * a % MOD, e * 2
        if k < n:
            bar.resize(w=e * U).text(e if e >= 8 else '')
            va.set(text=f'{BASE}{sup(e)} % MOD = {a}')
            tail = f'`a` 自乘成為 {e} 次方。'
        else:
            tail = '`a` 最後還會自乘一次，但不會再用到，圖上省略。'
        if b == '1':
            s.step(f'第 {k} 輪：最低位是 1，把 `a` 的 {old} 次方接到 `result`，累計 {got} 次方。{tail}')
        else:
            s.step(f'第 {k} 輪：最低位是 0，不需要 {old} 次方，`result` 不變。{tail}')
        c.style('dim' if b == '0' else 'ok')
        bar.style('pale')
    assert got == EXP and r == pow(BASE, EXP, MOD) == 921450052
    bar.style('dim')
    s.step('1 + 2 + 8 + 16 + 32 + 64 = 123，虛線框恰好填滿。`result` = 921450052，與範例的輸出相同。')
    return s
