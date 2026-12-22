from viz import *

K = [1, 2, 1, 3, 2, 7, 4, 2]


def shift():
    s = Scene('r = 4 時左端點最小是 2，因為索引 1 與索引 4 都是 2；r = 5 時這兩個 2 仍在視窗內，左端點不可能退回 1')
    for k, (r, title) in enumerate([(4, 'r = 4'), (5, 'r = 5')]):
        y = 44 + k * 172
        s.mono(14, y + 26, title, fs=17, anchor='start', fw=700)
        a = s.arr(110, y, K, size=52, gap=8, first=0)
        for i in range(r + 1, len(K)):
            a[i].style('dim')
        a[1].style('bad')
        a[4].style('bad')
        s.path(f'M{a.cx(1)} {y - 6} C{a.cx(1) + 20} {y - 34} {a.cx(4) - 20} {y - 34} {a.cx(4)} {y - 6}', stroke=C.R, sw=2)
        s.label((a.cx(1) + a.cx(4)) / 2, y - 36, '同樣是 2，不能同時在視窗內', fs=13, fill=C.R, fw=500)
        if k == 0:
            a.frame(2, 4)
            a.brace(2, 4, '以 r = 4 結尾的最長合法視窗，l = 2', color=C.V, fs=14)
        else:
            a.frame(1, 5, color=C.R, dash='7 5')
            a.brace(1, 5, '左端點退回 1，兩個 2 又同時在視窗內', color=C.R, fs=14)
            s.mark(a.cx(5) + 30, y - 4, False, r=11)
    return s


def run():
    s = Scene('範例 1 2 1 3 2 7 4 2 的滑動視窗：新加入的歌曲重複時，從左端移出歌曲，直到重複的那首離開；最長的視窗是 1 3 2 7 4')
    a = s.arr(112, 40, K, size=54, gap=8, first=0, name='k', style='dim')
    vals = sorted(set(K))
    w = s.arr(112, 172, vals, size=54, gap=8, first=0, name='inWindow', style='dim')
    pl = a.pointer(0, 'l', color=C.T, dy=4)
    pr = a.pointer(-1, 'r', up=False, dy=4).hide()
    f = a.frame(0, 0).hide()
    ln = s.var(470, 160, '視窗長度', 0, w=50, namew=84)
    va = s.var(470, 206, 'ans', 0, w=50, namew=84, style='idle')
    s.step('上排是 8 首歌，紫框是視窗 [l, r]，框內的歌曲必須互不相同。下排的 `inWindow` 每格對應一種出現過的編號，亮起代表目前在視窗內。兩排下方的數字都是索引。')
    inside, l, ans = set(), 0, 0
    for r, v in enumerate(K):
        va.set(style='idle')
        a.point(pr, r).show()
        s.phase(420)
        flag = w[vals.index(v)]
        out = []
        if v in inside:
            a[r].style('bad')
            flag.style('bad')
            j = next(i for i in range(l, r) if K[i] == v)
            a[j].style('bad')
            s.phase(620)
        l0 = l
        while v in inside:
            out.append(K[l])
            inside.discard(K[l])
            a[l].style('dim')
            w[vals.index(K[l])].style('dim')
            l += 1
            a.point(pl, l)
            a.fit(f, l, r - 1)
            ln.set(r - l)
            s.phase(460)
        inside.add(v)
        a[r].style('soft')
        flag.style('teal')
        a.fit(f, l, r)
        ln.set(r - l + 1)
        assert len(set(K[l:r + 1])) == r - l + 1 and (l == 0 or len(set(K[l - 1:r + 1])) < r - l + 2)
        if out:
            cap = f'r = {r}：編號 {v} 已經亮起，視窗內已有 {v}。從左端移出 {"、".join(map(str, out))}，l 由 {l0} 移到 {l}，再加入新的 {v}。'
        else:
            cap = f'r = {r}：編號 {v} 沒有亮起，直接加入視窗，長度變成 {r - l + 1}。'
        if r - l + 1 > ans:
            ans = r - l + 1
            va.set(ans, 'warm')
        s.step(cap)
    assert ans == 5
    pr.hide()
    pl.hide()
    for i in range(len(K)):
        a[i].style('ok' if 2 <= i <= 6 else 'dim')
    f.set(stroke=C.G)
    a.fit(f, 2, 6)
    for c in w:
        c.style('dim')
    ln.set(5)
    va.set(style='ok')
    s.step('8 首歌都處理完。最長的視窗出現在 r = 6，也就是綠色的 1 3 2 7 4，長度 5，與範例的輸出相同。')
    return s
