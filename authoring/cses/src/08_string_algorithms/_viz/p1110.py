"""1110 Minimal Rotation：兩個候選起點互相比較，較大的一方連同後面共 k + 1 個起點一次排除。"""
from viz import C, Scene

TEXT, OUT = 'acab', 'abac'


def _rounds(s):
    """依 AC 程式執行，回傳每一輪比出大小時的 (i, j, k, 較大的一方) 與結束時的 (i, j, k)。"""
    n, t = len(s), s + s
    i, j, k, out = 0, 1, 0, []
    while i < n and j < n and k < n:
        if t[i + k] == t[j + k]:
            k += 1
            continue
        big = 'i' if t[i + k] > t[j + k] else 'j'
        out.append((i, j, k, big))
        if big == 'i':
            i += k + 1
        else:
            j += k + 1
        if i == j:
            j += 1
        k = 0
    return out, (i, j, k)


def _spin(s, i):
    return s[i:] + s[:i]


def starts():
    """四個旋轉就是 t 中從四個起點各取 n 個字元。"""
    n, t = len(TEXT), TEXT * 2
    s = Scene('acab 接上自己得到 acabacab，從位置 0、1、2、3 各取 4 個字元，就是四個旋轉 acab、caba、abac、baca，其中 abac 的字典序最小')
    size, gap, x, y = 38, 6, 80, 40
    a = s.arr(x, y, list(t), first=0, size=size, gap=gap, fs=18, name='t')
    a.brace(0, n - 1, 's', down=False, color=C.INK3, fs=15, mono=True)
    a.brace(n, 2 * n - 1, '再接一份 s', down=False, color=C.INK3, fs=14)
    best = min(range(n), key=lambda i: t[i:i + n])
    assert t[best:best + n] == OUT
    for i in range(n):
        assert t[i:i + n] == _spin(TEXT, i)
        yy = a.low + 16 + i * (size + 9)
        s.arr(x + i * (size + gap), yy, list(t[i:i + n]), size=size, gap=gap, fs=18, index=False, style='ok' if i == best else 'pale')
        s.label(x - 12, yy + size / 2, f'起點 {i}', fs=14, fill=C.G if i == best else C.MUTED, anchor='end', fw=600 if i == best else None)
        if i == best:
            s.label(x + (best + n) * (size + gap) + 14, yy + size / 2, '字典序最小', fs=15, fill=C.G, anchor='start', fw=600)
    return s


def skip():
    """自訂例子：起點 4 比起點 0 大，兩邊各去掉開頭的字元之後，決定大小的仍是同一組 b 與 c。"""
    word, i, j, k = 'aabbaabc', 0, 4, 3
    n, t = len(word), word * 2
    assert (i, j, k, 'j') in _rounds(word)[0]
    s = Scene('自訂例子 aabbaabc：起點 4 與起點 0 的前 3 個字元相同，第 4 個字元 c 大於 b；兩邊各去掉開頭的字元之後，起點 5、6、7 也分別大於起點 1、2、3，四個起點一起排除')
    size, gap, x, y = 38, 6, 84, 14
    d = size + gap
    a = s.arr(x, y, list(t[:n]), first=0, size=size, gap=gap, fs=18, name='t')
    s.mono(a.cx(n) - 10, y + size / 2, '…', fs=18, fill=C.MUTED)
    a.brace(i, i + k, f'從 i = {i} 起的前 {k + 1} 個', color=C.V, fs=14, fw=600)
    a.brace(j, j + k, f'從 j = {j} 起的前 {k + 1} 個', color=C.T, fs=14, fw=600)
    top = a.low + 78
    step = 2 * size + 22
    for q in range(k + 1):
        yy = top + q * step
        up, dn = t[i + q:i + k + 1], t[j + q:j + k + 1]
        assert up[:-1] == dn[:-1] and up[-1] < dn[-1] and _spin(word, i + q) < _spin(word, j + q)
        for text, v, yr, last, color in ((up, i + q, yy, 'warm', C.V), (dn, j + q, yy + size + 4, 'bad', C.T)):
            row = s.arr(x + q * d, yr, list(text), first=0, size=size, gap=gap, fs=18, index=False, style='ok')
            row[len(text) - 1].style(last)
            s.label(x - 12, yr + size / 2, f'起點 {v}', fs=14, fill=color, anchor='end', fw=600)
        s.mark(x + (k + 1) * d + 26, yy + size + 2, ok=False)
        s.label(x + (k + 1) * d + 44, yy + size + 2, f'起點 {j + q} 較大，排除', fs=15, fill=C.R, anchor='start', fw=600)
    s.rect(x + k * d - 3, top - 6, size + 6, step * k + 2 * size + 16, fill='none', stroke=C.R, sw=1.8, rx=8, dash='6 5')
    s.label(x + k * d + size / 2, top - 22, f'同一組 {t[i + k]} 與 {t[j + k]}', fs=14, fill=C.R, fw=600)
    s.label(x - 60, top + step * k + 2 * size + 34, f'k = {k}，一次排除 {k} + 1 = {k + 1} 個起點，j 直接跳到 {j} + {k + 1} = {j + k + 1}', fs=16, anchor='start', fw=600)
    return s


def run():
    """範例 acab：三輪比較之後只剩起點 2。"""
    n, t = len(TEXT), TEXT * 2
    s = Scene('範例 acab：起點 0 與 1 比較後排除 1，起點 0 與 2 比較後排除 0 與 1，起點 2 與 3 比較後排除 3，只剩起點 2，答案是 abac')
    size, gap, x, y = 44, 6, 116, 12
    d = size + gap
    a = s.arr(x, y, list(t), first=0, size=size, gap=gap, fs=19, name='t', index=False)
    yc = y + size + 8
    chip = [s.cell(a[q].x, yc, size, 26, q, 'plain', fs=15) for q in range(n)]
    for q in range(n, 2 * n):
        s.mono(a.cx(q), yc + 13, q, fs=13, fill=C.MUTED)
    s.label(x - 12, yc + 13, '起點', fs=14, fill=C.MUTED, anchor='end')
    cross = [s.mark(a[q].x + size - 3, yc + 2, ok=False, r=8).hide() for q in range(n)]
    ptr = {'i': s.pointer(a.cx(0), yc + 31, 'i'), 'j': s.pointer(a.cx(1), yc + 31, 'j', color=C.T)}
    yr = yc + 94
    row = {v: s.arr(x, yr + r * (size + 8), [''] * n, first=0, size=size, gap=gap, fs=19, index=False) for r, v in enumerate('ij')}
    name = {v: s.label(x - 12, yr + r * (size + 8) + size / 2, '', fs=14, fill=color, anchor='end', fw=600)
            for r, (v, color) in enumerate((('i', C.V), ('j', C.T)))}
    kp = row['j'].pointer(0, 'k = 0', color=C.INK3)
    xr = x + n * d + 22
    note = s.mono(xr, yr + 30, '', fs=16, anchor='start', fw=600)
    more = s.label(xr, yr + 62, '', fs=15, anchor='start', fill=C.R, fw=600)

    pos = {'i': 0, 'j': 1}
    out = set()

    def clear():
        """收起上一次比較的標示。"""
        for c in a:
            c.style('plain')
        for v in 'ij':
            for c in row[v]:
                c.style('plain')
        note.set(text='')
        more.set(text='')

    def look():
        """起點列：i 紫、j 青、已排除的灰色；下方兩列換成從 i、j 開始的旋轉，k 回到 0。"""
        clear()
        same = pos['i'] == pos['j']
        for v, side in (('i', -1), ('j', 1)):
            ptr[v].move(a.cx(pos[v]) + (11 * side if same else 0))
            inside = pos[v] < n
            for q in range(n):
                row[v][q].text(t[pos[v] + q] if inside else '').style('plain' if inside else 'dim')
            name[v].set(text=f'從 {v} = {pos[v]} 開始' if inside else f'{v} = {pos[v]} 超過 {n - 1}')
        for q in range(n):
            chip[q].style('dim' if q in out else 'soft' if q == pos['i'] else 'teal' if q == pos['j'] else 'plain')
        at_k(0)
        if max(pos.values()) >= n:
            kp.hide()

    def at_k(k):
        kp.move(row['j'].cx(k))
        kp.t.set(text=f'k = {k}')

    def mark(i, j, k, si, sj):
        """比較 t[i + k] 與 t[j + k]，上排與下方兩列標成同樣的顏色。"""
        for c in a:
            c.style('plain')
        for v, at, style in (('i', i, si), ('j', j, sj)):
            row[v][k].style(style)
            a[at + k].style(style)

    look()
    s.step('上排是 t = s + s，下方的 0 到 3 是四個旋轉的起點，目標是找出最小的旋轉。`i` = 0、`j` = 1 是目前的候選起點，再下面兩列是從兩者開始的旋轉。')
    rounds, end = _rounds(TEXT)
    for i, j, k, big in rounds:
        assert (pos['i'], pos['j']) == (i, j)
        for q in range(k):
            assert t[i + q] == t[j + q]
            mark(i, j, q, 'ok', 'ok')
            note.set(text=f't[{i + q}] = t[{j + q}] = {t[i + q]}', fill=C.G)
            s.phase(800)
            at_k(q + 1)
            s.step(f'`k` = {q} 時，t[{i + q}] 與 t[{j + q}] 都是 {t[i + q]}，還分不出大小。`k` 變成 {q + 1}，繼續比較下一個字元。')
        mark(i, j, k, 'bad' if big == 'i' else 'warm', 'bad' if big == 'j' else 'warm')
        at = pos[big]
        note.set(text=f't[{i + k}] = {t[i + k]} {"<" if big == "j" else ">"} t[{j + k}] = {t[j + k]}', fill=C.INK3)
        more.set(text=f'從 {at} 開始的旋轉較大')
        s.step(f'`k` = {k}，t[{i + k}] = {t[i + k]}，t[{j + k}] = {t[j + k]}，{t[at + k]} 比較大，所以從 {at} 開始的旋轉比較大。')
        # 先排除，再跳
        gone = list(range(at, at + k + 1))
        out.update(gone)
        for q in gone:
            chip[q].style('dim')
            cross[q].show()
        for c in row[big]:
            c.style('dim')
        s.phase(800)
        pos[big] = at + k + 1
        look()
        s.step(f'上一步的 `k` = {k}，所以排除 {k} + 1 = {k + 1} 個起點，也就是起點 {" 與 ".join(map(str, gone))}，變成灰色。`{big}` 跳到 {at} + {k + 1} = {pos[big]}。')
        if pos['i'] == pos['j']:
            pos['j'] += 1
            look()
            s.step(f'上一步的 `i` 與 `j` 都是 {pos["i"]}，兩列完全相同，比較沒有意義。兩個候選起點必須不同，所以把 `j` 加一，變成 {pos["j"]}。')
    assert (pos['i'], pos['j']) == end[:2] and pos['j'] >= n
    left = [q for q in range(n) if q not in out]
    assert left == [min(pos.values())] and t[left[0]:left[0] + n] == OUT
    best = left[0]
    for q in range(n):
        row['i'][q].style('okfill')
        a[best + q].style('ok')
    chip[best].style('okfill')
    more.set(text=f'答案是 {OUT}', fill=C.G, y=yr + size / 2)
    s.step(f'`j` = {pos["j"]} 超過最後一個起點 {n - 1}，迴圈結束。沒有被排除的只剩起點 {best}，答案是 t[{best}..{best + n - 1}] = {OUT}，與範例輸出相同。')
    return s
