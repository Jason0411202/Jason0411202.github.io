from viz import *
from itertools import permutations


def trie():
    word = 'aabac'
    leaves = sorted(set(''.join(p) for p in permutations(word)))
    assert len(leaves) == 20
    s = Scene('aabac 的所有排列畫成一棵樹，20 個葉子由左到右就是字典序')
    x0, dx, ys = 30, 34, [22, 66, 110, 154, 198]
    X = {}
    for d in range(1, 6):
        for pre in sorted(set(w[:d] for w in leaves)):
            idx = [i for i, w in enumerate(leaves) if w[:d] == pre]
            X[pre] = x0 + dx * (idx[0] + idx[-1]) / 2
    edge, node = {}, {}
    for pre in X:
        d = len(pre)
        if d > 1:
            edge[pre] = s.line(X[pre[:-1]], ys[d - 2] + 11, X[pre], ys[d - 1] - 11, stroke=C.LINE, sw=1.5)
    for pre in X:
        g = s.g(X[pre], ys[len(pre) - 1])
        g.r = g.circle(0, 0, 11, fill=C.PAPER, stroke=C.LINE2, sw=1.3)
        g.t = g.mono(0, 0, pre[-1], fs=14, fw=600)
        node[pre] = g
    out = s.mono(353, 248, '', fs=24, fw=700, fill=C.V)
    cnt = s.label(470, 248, '', fs=15, fill=C.MUTED, anchor='start')

    def light(w, prev=None):
        for pre in X:
            on = w.startswith(pre)
            node[pre].r.set(fill=C.V if on else C.PAPER, stroke=C.V if on else C.LINE2)
            node[pre].t.set(fill=C.WHITE if on else C.INK)
            if pre in edge:
                edge[pre].set(stroke=C.V if on else C.LINE, sw=3 if on else 1.5)
        out.set(text=w)
        cnt.set(text=f'第 {leaves.index(w) + 1} 個')

    s.step('由上往下，每一層決定一個位置的字母。從最上面走到最下面的一條路，就是一種排列。同一個分岔底下的字母由左到右依序是 a、b、c。')
    light(leaves[0])
    s.step('排序後的 aaabc 對應最左邊的葉子，也就是字典序最小的排列。')
    for i in (1, 2, 3):
        light(leaves[i])
        a, b = leaves[i - 1], leaves[i]
        k = next(j for j in range(5) if a[j] != b[j])
        s.step(f'呼叫一次 `next_permutation`，換到右邊的下一個葉子：{a} 變成 {b}。前 {k} 個字母不變，只改後面的部分。')
    for i in range(4, 20):
        light(leaves[i])
        if i < 19:
            s.phase(210)
    s.step('重複呼叫，每個葉子都恰好經過一次，直到最右邊的 cbaaa。右邊沒有葉子了，`next_permutation` 回傳 `false`，共 20 個字串。')
    return s


def collapse():
    s = Scene('把三個 a 標上編號時有 6 種不同的排列，去掉編號之後都是同一個字串 aaabc')
    col = [C.V, C.T, C.O]
    fill = [C.VL, C.TL, C.OL]
    x0, w = 20, 34
    for k, p in enumerate(permutations(range(3))):
        cx = x0 + (k % 2) * 200
        y = 20 + (k // 2) * 48
        for j in range(5):
            c = s.cell(cx + j * w, y, w - 3, 34, 'aaabc'[j], 'idle', fs=16)
            if j < 3:
                c.r.set(fill=fill[p[j]], stroke=col[p[j]], sw=1.6)
                c.t.set(text=f'a{sub(p[j] + 1)}', fill=col[p[j]])
    s.arrow(428, 86, 500, 86, sw=2)
    s.label(464, 66, '去掉編號', fs=14, fill=C.MUTED)
    for j in range(5):
        s.cell(512 + j * w, 69, w - 3, 34, 'aaabc'[j], 'ok', fs=16)
    s.label(210, 172, '3! = 6 種標上編號的排列', fs=15, fw=600)
    s.label(596, 172, '1 個字串', fs=15, fw=600, fill=C.G)
    return s
