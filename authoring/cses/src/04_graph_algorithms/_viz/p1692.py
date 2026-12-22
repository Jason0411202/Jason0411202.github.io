from viz import *


def _solve(n):
    """與 AC 程式相同的遞迴 DFS。回傳（事件清單, ans, 答案）。事件是 ('go', u, 位元, v) 或 ('back', u, 位元, v)，順序就是走過與退回的順序。"""
    mask, used, ans, log = (1 << (n - 1)) - 1, [False] * (1 << n), [], []

    def dfs(u):
        for b in range(2):
            e = (u << 1) | b
            if not used[e]:
                used[e] = True
                log.append(('go', u, b, e & mask))
                dfs(e & mask)
                ans.append(b)
                log.append(('back', u, b, e & mask))

    dfs(0)
    ans = ''.join(map(str, ans))
    return log, ans, '0' * (n - 1) + ans[::-1]


def _bits(x, k):
    return format(x, f'0{k}b')


LOG2, ANS2, OUT2 = _solve(2)
LOG3, ANS3, OUT3 = _solve(3)
assert OUT2 == '00110' and ANS2 == '0110'
assert OUT3 == '0001011100' and ANS3 == '00111010' and _solve(1)[2] == '01'
for _n in range(1, 9):
    _out = _solve(_n)[2]
    assert len(_out) == 2 ** _n + _n - 1 and len({_out[i:i + _n] for i in range(2 ** _n)}) == 2 ** _n
# 內文提到的兩種錯誤寫法：走過的當下就寫下位元；退回時加入，但沒有反轉
_early = '0' + ''.join(str(e[2]) for e in LOG2 if e[0] == 'go')
assert _early == '00101' and '11' not in _early
_raw = '00' + ANS3
assert _raw == '0000111010' and '100' not in _raw and _raw.startswith('0000')


def window():
    """長度的下限：每種字串需要一個起點，最後一個起點之後還要 n - 1 格。"""
    s = Scene('字串 00110 有 5 格，從第 1 到第 4 格開始的長度 2 子字串依序是 00、01、11、10，第 5 格後面不夠長，不能當作起點')
    w, gap, x0, y0 = 58, 8, 60, 44
    X = lambda i: x0 + i * (w + gap)
    assert len(OUT2) == 5
    for i, ch in enumerate(OUT2):
        s.cell(X(i), y0, w, 48, ch, 'soft' if i < 4 else 'warm', fs=22)
    s.brace(X(0), X(3) + w, y0 - 8, '4 個起點，每種字串各要 1 個', down=False, color=C.V, fs=16, fw=700)
    s.brace(X(4), X(4) + w, y0 - 8, '再多 1 格', down=False, color=C.O, fs=16, fw=700)
    seen = []
    for i in range(4):
        y = 116 + i * 40
        sub = OUT2[i:i + 2]
        seen.append(sub)
        s.cell(X(i), y, 2 * w + gap, 32, sub, 'plain', fs=19)
        s.label(X(4) + w + 30, y + 16, f'從第 {i + 1} 格開始', fs=16, fill=C.INK3, anchor='start')
    assert sorted(seen) == ['00', '01', '10', '11']
    return s


def edge():
    """點與邊的定義：接上一個位元，再去掉最前面的位元。"""
    s = Scene('點 01 接上位元 1 得到 011，去掉最前面的 0 之後剩下 11，所以有一條代表 011 的邊從點 01 指向點 11')
    w, gap, x0 = 46, 6, 230
    X = lambda i: x0 + i * (w + gap)
    rows = [('目前在點 01', '01', ('soft', 'soft')),
            ('接上位元 1，得到 011', '011', ('soft', 'soft', 'warmfill')),
            ('去掉最前面的位元，剩下 11', '011', ('ghost', 'teal', 'teal'))]
    for k, (text, sub, st) in enumerate(rows):
        y = 10 + k * 58
        s.label(x0 - 20, y + 21, text, fs=16, anchor='end', fw=500, fill=C.INK3)
        for i, (ch, c) in enumerate(zip(sub, st)):
            s.cell(X(i), y, w, 42, ch, c, fs=20)
    u, b = 0b01, 1
    e = (u << 1) | b
    assert (_bits(e, 3), _bits(e & 0b11, 2)) == ('011', '11')
    g = s.graph({'01': (460, 89), '11': (660, 89)}, [('01', '11', '011')], directed=True, r=26, fs=18, edge='warm', wfs=18)
    g['01'].style('soft')
    g['11'].style('teal')
    s.label(560, 148, '點 01 到點 11 的邊，代表 011', fs=16, fw=600)
    s.line(412, 0, 412, 172, stroke=C.LINE, dash='4 5')
    return s


POS3 = {'00': (110, 112), '01': (280, 32), '10': (280, 192), '11': (450, 112)}


def walk():
    """n = 3 的圖：沿著歐拉迴路走，每走一條邊就寫下一個位元。"""
    s = Scene('n 等於 3 的圖有 4 個點、8 條邊。從 00 出發依序走 000、001、010、101、011、111、110、100，每走一條邊接上一個位元，寫出 0001011100')
    edges = [(_bits(u, 2), _bits((u << 1 | b) & 3, 2), _bits(u << 1 | b, 3)) for u in range(4) for b in range(2)]
    g = s.graph(POS3, edges, directed=True, r=25, fs=18, edge='ink', wfs=16, bend={('00', '00'): 'left', ('11', '11'): 'right', ('01', '10'): 56, ('10', '01'): 56})
    # 依答案由前往後，每 3 個位元就是一條邊
    route = [OUT3[i:i + 3] for i in range(8)]
    assert sorted(route) == sorted(e[2] for e in edges) and route[0][:2] == route[-1][1:] == '00'
    x0, y0, w, gap = 62, 262, 40, 6
    X = lambda i: x0 + i * (w + gap)
    cell = [s.cell(X(i), y0, w, 42, '', 'ghost', fs=20) for i in range(10)]
    s.label(X(0), y0 - 18, '寫出的字串', fs=15, anchor='start', fw=600)
    f = s.rect(X(0) - 4, y0 - 4, 3 * w + 2 * gap + 8, 50, fill='none', stroke=C.V, sw=2.8, rx=9, op=0)
    for i in range(2):
        cell[i].text(OUT3[i]).style('soft')
    g['00'].style('on')
    s.step('n = 3 的例子。圓圈是長度 2 的字串，紫色是目前的點；箭頭是長度 3 的字串。從 00 出發，先寫下 00，目標是把 8 個箭頭各走一次。')

    def go(i, ms=None):
        """走第 i 條邊，寫下第 i + 2 格。"""
        e = route[i]
        if i:
            p = route[i - 1]
            g.edge(p[:2], p[1:]).style('ok')
        g[e[:2]].style('plain')
        g[e[1:]].style('on')
        g.edge(e[:2], e[1:]).style('on')
        cell[i + 2].text(e[2]).style('soft')
        f.set(x=X(i) - 4).show()
        assert ''.join(OUT3[i:i + 3]) == e
        if ms:
            s.phase(ms)

    go(0)
    s.step('走 000：接上 0，又回到點 00。紫框是字串最後的 3 個位元，正好是剛走過的 000。')
    go(1)
    s.step('走 001：接上 1，抵達點 01。紫框往右移一格，最後的 3 個位元變成 001。綠色是先前走過的箭頭。')
    go(2, 900)
    go(3)
    s.step('接著走 010 抵達點 10，再走 101 回到點 01。')
    go(4, 900)
    go(5)
    s.step('點 01 還剩 011 沒走過，沿著 011 抵達點 11，再走 111 回到點 11。')
    go(6, 900)
    go(7)
    s.step('最後走 110 與 100，回到出發的點 00。')
    g.edge('10', '00').style('ok')
    g['00'].style('plain')
    f.hide()
    for c in cell:
        c.style('ok')
    s.step('8 個箭頭各走一次，所以 8 種長度 3 的字串各出現一次。答案是 0001011100，長度 2 + 8 = 10。')
    return s


def run():
    """範例推演：遞迴 DFS 先走過，退回時才加入位元。"""
    s = Scene('在範例 n 等於 2 的圖上執行 dfs：先走 00、01、10 回到點 0，退回 10；在點 1 再走 11，依序退回 11、01、00。退回時加入的位元是 0110，反轉並補上起點 0 得到 00110')
    pos = {'0': (170, 90), '1': (390, 90)}
    edges = [('0', '0', '00'), ('0', '1', '01'), ('1', '0', '10'), ('1', '1', '11')]
    g = s.graph(pos, edges, directed=True, r=26, fs=20, edge='ink', wfs=17,
                bend={('0', '0'): 'left', ('1', '1'): 'right', ('0', '1'): 60, ('1', '0'): 60})
    x0 = 190
    st = s.queue(x0, 176, 4, w=52, h=38, gap=8, fs=19)
    out = s.queue(x0, 244, 4, w=52, h=38, gap=8, fs=19)
    s.label(x0 - 16, 202, '還沒退回的邊', fs=16, fw=600, anchor='end')
    name = s.mono(x0 - 16, 270, 'ans', fs=17, fw=600, anchor='end')
    final = [s.cell(x0 + 7 + (i - 1) * 60, 318, 52, 38, ch, 'ok', fs=19).hide() for i, ch in enumerate(OUT2)]
    lab = s.label(x0 - 76, 337, '答案', fs=16, fw=600, anchor='end').hide()
    g['0'].style('on')
    s.step('範例 n = 2。圓圈是長度 1 的字串，紫色是目前的點；箭頭是長度 2 的字串，走過之後先放進「還沒退回的邊」。從點 0 出發，目標是把 4 個箭頭各走一次。')

    def go(k, ms=650):
        kind, u, b, v = LOG2[k]
        assert kind == 'go'
        g.edge(str(u), str(v)).style('on')
        g[str(u)].style('plain')
        g[str(v)].style('on')
        st.push(f'{u}{b}')
        s.phase(ms)

    def back(k, ms=520):
        """退回一條邊：把它的位元移到 ans，位置回到這條邊的起點。"""
        kind, u, b, v = LOG2[k]
        assert kind == 'back' and st.values()[-1] == f'{u}{b}'
        c = st.items[-1][1]
        c.style('warm')
        s.phase(ms)
        d = out.push(b, style='warm')
        target = d.x, d.y
        d.move(c.x, c.y).hide()
        s.phase(30)
        st.pop(-1)
        d.show().move(*target)
        g.edge(str(u), str(v)).style('ok')
        g[str(v)].style('plain')
        g[str(u)].style('on')
        s.phase(ms)

    assert [e[0] for e in LOG2] == ['go', 'go', 'go', 'back', 'go', 'back', 'back', 'back']
    for k in range(3):
        go(k)
    s.step('每個點先試接上 0 的箭頭，再試接上 1 的箭頭。依序走過 00、01、10，回到點 0。')
    g['0'].style('bad')
    s.phase(900)
    back(3)
    s.step('點 0 的兩個箭頭都走過了，退回最後走的 10，箭頭變成綠色。退回的時候才把這條邊接上的位元 0 加入 `ans`。')
    go(4)
    s.step('退回點 1 之後，箭頭 11 還沒走過。沿著 11 走，又回到點 1。')
    g['1'].style('bad')
    s.phase(900)
    for k in (5, 6, 7):
        back(k)
    assert ''.join(map(str, out.values())) == ANS2 and len(st) == 0
    s.step('點 1 的兩個箭頭也都走過了，依序退回 11、01、00，把 1、1、0 加入 `ans`。4 條邊都已經退回，搜尋結束。')
    cells = [c for _, c in out.items]
    for c, x in zip(cells, [c.x for c in cells][::-1]):
        c.move(x)
    name.set(text='反轉')
    g['0'].style('plain')
    s.phase(900)
    lab.show()
    for c in final:
        c.show()
    s.step('`ans` 是從最後一條邊往前記錄的，要反轉過來。前面再補上起點 0，得到 00110，與範例相同。')
    return s
