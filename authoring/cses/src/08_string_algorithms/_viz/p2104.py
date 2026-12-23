"""2104 Pattern Positions：掃描時記錄每個節點第一次停留的位置，掃描後由深到淺沿失配指標取較小值。
自動機的位置、大小與顏色和 p2103.py 相同，兩題只差在節點旁的數字與合併的方式。"""
from viz import C, Scene

TEXT = 'aybabtu'
WORDS = ['bab', 'abc', 'a']
OUT = [3, -1, 1]
BEND = {5: 0, 2: 0, 3: 0}
PX = 340  # 右側說明區的左緣
INF = 10 ** 9


def _show(x):
    return '∞' if x == INF else x


def _tree(s, note):
    """左邊的自動機：失配指標畫成灰色虛線，節點旁的粗體數字由 _tags 建立。"""
    t = s.trie(WORDS, 86, 106, dx=150, dy=74, r=21, fs=14, bend=BEND, right=(1, 2, 3))
    assert t.str == ['', 'b', 'ba', 'bab', 'a', 'ab', 'abc'] and t.order == [4, 1, 5, 2, 6, 3]
    for v in t.order:
        if t.fail[v]:
            t.link(v).style('dim')
    s.label(40, 48, note, fs=13, fill=C.MUTED, anchor='start')
    return t


def _tags(t, text):
    """每個節點旁邊的粗體數字，放在編號的下方。"""
    out = {}
    for v in t:
        side = 1 if v in (1, 2, 3) else -1
        x, y = t.pos[v]
        t.ids[v].set(x=x + side * 32)
        out[v] = t.tag(v, text, side='right' if side > 0 else 'left', fs=18, color=C.MUTED).set(x=x + side * 32, y=y + 10)
    return out


def _text(s):
    """右上角的字串與紫色外框，回傳 (字串, 外框, 移動外框的函式)。"""
    size, gap = 34, 5
    row = s.arr(PX, 40, list(TEXT), first=1, size=size, gap=gap, fs=17)
    cur = s.rect(PX, 36, 10, size + 8, fill='none', stroke=C.V, sw=2.6, rx=9, op=0)

    def frame(i, L):
        """框住以第 i 個字元結尾、長度 L 的部分。"""
        if L == 0:
            cur.hide()
        else:
            cur.set(x=row.cx(i - L + 1) - size / 2 - 4, width=L * (size + gap) - gap + 8).show()

    return row, cur, frame


def _panel(s, t):
    """目前節點、模式字串的答案，以及之後才出現的處理順序。"""
    note = s.label(PX, 124, '', fs=15, fill=C.INK3, anchor='start')
    s.label(PX, 162, '模式字串', fs=13, fill=C.MUTED, anchor='start')
    ans, how = [], []
    for k, w in enumerate(WORDS):
        yy = 188 + k * 34
        s.mono(PX, yy, w, fs=17, fw=600, anchor='start')
        ans.append(s.pill(PX + 78, yy, '', 'plain', w=58, h=26, mono=True, fs=15))
        how.append(s.label(PX + 118, yy, '', fs=15, anchor='start', fill=C.INK3))
    turn = s.g(0, 0, op=0)
    turn.label(PX, 300, '由深到淺的處理順序', fs=13, fill=C.MUTED, anchor='start')
    x, turn.pill_of = PX, {}
    for v in t.order[::-1]:
        c = turn.pill(x, 324, t.str[v], 'plain', fs=14, pad=9, h=26, anchor='start', mono=True)
        turn.pill_of[v] = c
        x += c.w + 7
    return note, ans, how, turn


def _first(w):
    """暴力法：w 在 TEXT 中最早的結尾位置。"""
    k = TEXT.find(w)
    return INF if k < 0 else k + len(w)


def start():
    """同一個模式字串每次出現的長度相同，結尾最早就是開頭最早。"""
    text, w = 'cabaab', 'ab'
    ends = [i + len(w) for i in range(len(text)) if text[i:i + len(w)] == w]
    assert ends == [3, 6]
    s = Scene('自訂例子 cabaab 中的 ab 在位置 3 與位置 6 結尾，長度都是 2，開頭是 2 與 5，結尾最早的一次開頭也最早')
    size, gap, x = 42, 5, 40
    row = s.arr(x, 26, list(text), first=1, size=size, gap=gap, fs=18)
    for k, e in enumerate(ends):
        b, y = e - len(w) + 1, 112 + k * 62
        for j, c in enumerate(w):
            s.cell(row.cx(b + j) - size / 2, y, size, 30, c, 'pale' if k else 'ok', 17, 5)
        s.label(row.cx(b), y + 42, '開頭', fs=13, fill=C.MUTED)
        s.label(row.cx(e), y + 42, '結尾', fs=13, fill=C.MUTED)
        s.label(352, y + 15, f'結尾 {e}，開頭 {e} - {len(w)} + 1 = {b}', fs=16, anchor='start', fw=600, fill=C.INK if k else C.G)
    return s


def merge():
    """同一條失配鏈，相加得到次數，取較小值得到最早的結尾位置。"""
    t = Scene('x').trie(WORDS)
    count, first, v = [0] * len(t), [INF] * len(t), 0
    for i, ch in enumerate(TEXT, 1):
        v = t.go(v, ch)
        count[v] += 1
        first[v] = min(first[v], i)
    path, v = [], 3
    while v:
        path.append(v)
        v = t.fail[v]
    assert [t.str[v] for v in path] == ['bab', 'ab', 'b']
    s = Scene('失配鏈 bab、ab、b：停留次數 1、0、1 相加之後 b 是 2 次；第一次停留的位置 5、無、3 取較小值之後 b 是 3')
    xs = [168, 348, 528]
    for q, (a, b, val) in enumerate((('Counting Patterns', '次數相加', count), ('Pattern Positions', '位置取較小值', first))):
        y, val, eq = 62 + q * 116, val[:], {}
        for u, f in zip(path, path[1:]):
            got = val[f] + val[u] if q == 0 else min(val[f], val[u])
            eq[f] = (f'{val[f]} + {val[u]}' if q == 0 else f'min({_show(val[f])}, {_show(val[u])})') + f' = {got}'
            val[f] = got
        s.label(12, y - 11, a, fs=14, fill=C.MUTED, anchor='start')
        s.label(12, y + 12, b, fs=16, fw=700, anchor='start')
        for k, u in enumerate(path):
            last = k == 2
            s.cell(xs[k] - 24, y - 24, 48, 48, t.str[u], 'okfill' if last else 'soft', 17, 24)
            s.mono(xs[k], y + 42, eq.get(u, val[u]), fs=17, fw=700, fill=C.G if last else C.INK)
            if not last:
                s.arrow(xs[k] + 30, y, xs[k + 1] - 30, y, stroke=C.O, sw=2.2, dash='5 4')
                s.label((xs[k] + xs[k + 1]) / 2, y - 15, f'{"加" if q == 0 else "傳"} {val[u]}', fs=15, fill=C.O, fw=600)
        s.label(564, y, 'b 出現 2 次' if q == 0 else 'b 最早在位置 3 結尾', fs=15, anchor='start', fw=600, fill=C.G)
        assert val[1] == (sum(TEXT[i] == 'b' for i in range(len(TEXT))) if q == 0 else _first('b')) == (2 if q == 0 else 3)
    return s


def run():
    """掃描字串、記錄第一次停留的位置，再由深到淺取較小值。"""
    s = Scene('掃描 aybabtu 時 a、b、ba、bab 第一次停留的位置是 1、3、4、5，ab 與 abc 沒有停留過；由深到淺取較小值之後 ab 變成 5，三個答案是 3、-1、1')
    t = _tree(s, '粗體數字：第一次停留的位置 firstEnd')
    num = _tags(t, '∞')
    row, cur, frame = _text(s)
    note, ans, how, turn = _panel(s, t)
    first, seen = [INF] * len(t), set()

    def paint(*hot):
        for u in t:
            t[u].style('on' if u in hot else 'pale' if u in seen else 'plain')
        for e in t.links.values():
            e.style('dim')

    def put(new=None):
        """更新節點旁的數字，剛改變的標成橙色。"""
        for u in t:
            num[u].set(text=_show(first[u]), fill=C.O if u == new else C.INK if first[u] < INF and u else C.MUTED)

    paint(0)
    s.step('左邊是模式字串 bab、abc、a 的自動機，灰色虛線是失配指標，沒有畫出來的都指向根。節點旁的粗體數字是第一次停留的位置，∞ 代表還沒停留過。')
    text = {
        1: '讀完第 1 個字元 a，停在節點 a，記下位置 1。紫框是目前節點代表的部分，也就是已讀部分的結尾。',
        2: '讀完第 2 個字元 y，沒有節點接得上，停在根，記下位置 2。停留過的節點改成淺紫色。',
        3: '讀完第 3 個字元 b，停在節點 b，記下位置 3。',
        4: '讀完第 4 個字元 a，停在節點 ba，記下位置 4。',
        5: '讀完第 5 個字元 b，停在節點 bab，記下位置 5。',
        7: '讀完第 6、7 個字元都停在根。根已經記過較早的位置 2，所以不再改變。掃描結束，ab 與 abc 仍是 ∞。',
    }
    v = 0
    for i, ch in enumerate(TEXT, 1):
        row[i].style('soft')
        put()
        while v and ch not in t.kid[v]:
            v = t.fail[v]
            if i > 5:
                note.set(text='沿失配指標往回走')
                paint(v)
                frame(i - 1, len(t.str[v]))
                s.phase(420)
        v = t.kid[v].get(ch, 0)
        new = i < first[v]
        first[v] = min(first[v], i)
        seen.add(v)
        paint(v)
        put(v if new else None)
        frame(i, len(t.str[v]))
        note.set(text=f'目前節點：{t.str[v] or "根"}')
        assert new == (i <= 5)
        if i in text:
            s.step(text[i])
        else:
            s.phase(600)
    assert first == [2, 3, 4, 5, 1, INF, INF]

    # 由深到淺取較小值
    seq = t.order[::-1]
    assert seq == [3, 6, 2, 5, 1, 4]
    say = {
        3: '由最深的節點開始處理。讀完第 5 個字元時停在 bab，字串在這裡也以 ab 結尾，所以把 5 傳給 ab：∞ 與 5 取較小值，變成 5。',
        6: 'abc 旁邊仍是 ∞，它的失配指標指向根，取較小值不會改變根的 2。',
        2: 'ba 把 4 傳給 a。a 已經記了較早的 1，取較小值仍是 1：第 4 個字元的 a 不是第一次出現。',
        5: 'ab 把第 8 步收到的 5 傳給 b。b 已經記了較早的 3，取較小值仍是 3。',
        4: 'b 與 a 的失配指標都指向根，根變成 2、3、1 之中最小的 1。根代表空字串，不是模式字串，這個數字用不到。',
    }
    turn.show()
    for u in seq:
        f = t.fail[u]
        both = (1, 4) if u == 4 else (u,)  # b 與 a 都傳給根，合在同一步
        paint(*both)
        for w in seq:
            turn.pill_of[w].style('on' if w in both else 'pale' if seq.index(w) < seq.index(u) else 'plain')
        for c in row:
            c.style('idle')
        put()
        both_eq = [2, 3] if u == 4 else [first[f]]
        assert min(both_eq) == first[f] and (u != 4 or first[1] == 3)
        note.set(text=f'{t.str[f] or "根"}：min({", ".join(str(_show(x)) for x in both_eq + [first[u]])}) = {_show(min(first[f], first[u]))}', fill=C.O)
        # 紫框是 u 最早的一次出現，橙色是在同一個位置結尾的 fail[u]
        if first[u] < INF and f:
            frame(first[u], len(t.str[u]))
            row.style(first[u] - len(t.str[f]) + 1, first[u], 'warm')
        else:
            cur.hide()
        if f:
            t.link(u).style('warm')
            s.phase(800)
        new = first[u] < first[f]
        first[f] = min(first[f], first[u])
        put(f if new else None)
        if f:
            t[f].style('warm')
        if u in say:
            s.step(say[u])
        else:
            s.phase(700)
        assert new == (u in (3, 4))
    assert all(first[u] == _first(t.str[u]) for u in t if u) and first[5] == 5 and first[0] == 1

    paint()
    put()
    for w in seq:
        turn.pill_of[w].style('pale')
    note.set(text='答案：結尾位置 - 長度 + 1', fill=C.INK3)
    cap = {
        0: '換算成開頭位置。bab 的結尾節點旁寫著 5，也就是最早在位置 5 結尾；長度是 3，所以從 5 - 3 + 1 = 3 開始，即綠色的部分。',
        2: 'abc 的結尾節點旁仍是 ∞，代表沒有出現，輸出 -1。a 的結尾節點旁寫著 1，從 1 - 1 + 1 = 1 開始。三個答案與範例輸出相同。',
    }
    for k, w in enumerate(WORDS):
        e, L = first[t.end[k]], len(w)
        ok = e < INF
        got = e - L + 1 if ok else -1
        assert got == OUT[k] and (TEXT.find(w) + 1 or -1) == got
        if ok:
            row.style(got, e, 'okfill')
        t[t.end[k]].style('okfill' if ok else 'dim')
        num[t.end[k]].set(fill=C.G if ok else C.MUTED)
        ans[k].text(got).style('ok' if ok else 'plain')
        how[k].set(text=f'{e} - {L} + 1' if ok else '沒有出現')
        if k in cap:
            s.step(cap[k])
        else:
            s.phase(700)
    return s
