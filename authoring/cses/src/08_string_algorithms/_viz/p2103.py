"""2103 Counting Patterns：掃描時記錄每個節點的停留次數，掃描後由深到淺沿失配指標累加。
自動機的位置、大小與顏色和 p2104.py 相同，兩題只差在節點旁的數字與合併的方式。"""
from viz import C, Scene

TEXT = 'aybabtu'
WORDS = ['bab', 'abc', 'a']
OUT = [1, 0, 2]
BEND = {5: 0, 2: 0, 3: 0}
PX = 340  # 右側說明區的左緣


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
    ans = []
    for k, w in enumerate(WORDS):
        yy = 188 + k * 34
        s.mono(PX, yy, w, fs=17, fw=600, anchor='start')
        ans.append(s.pill(PX + 78, yy, '', 'plain', w=58, h=26, mono=True, fs=15))
    turn = s.g(0, 0, op=0)
    turn.label(PX, 300, '由深到淺的處理順序', fs=13, fill=C.MUTED, anchor='start')
    x, turn.pill_of = PX, {}
    for v in t.order[::-1]:
        c = turn.pill(x, 324, t.str[v], 'plain', fs=14, pad=9, h=26, anchor='start', mono=True)
        turn.pill_of[v] = c
        x += c.w + 7
    return note, ans, turn


def _occ(w):
    """暴力法：w 在 TEXT 中每次出現的結尾位置。"""
    return [i + len(w) for i in range(len(TEXT)) if TEXT[i:i + len(w)] == w]


def chain():
    """每個位置讀完後，失配鏈上的字串都在這裡結尾。"""
    s = Scene('讀完 aybabtu 的第 4 個字元停在 ba，失配鏈再經過 a；讀完第 5 個字元停在 bab，失配鏈再經過 ab 與 b。每個字串在這個位置各出現一次')
    t = Scene('x').trie(WORDS)
    size, gap, x = 40, 4, 40
    row = s.arr(x, 26, list(TEXT), first=1, size=size, gap=gap, fs=18)
    y, v, rows, times = 104, 0, [], 0
    for i, ch in enumerate(TEXT, 1):
        v = t.go(v, ch)
        if not v:
            continue
        if rows:
            s.line(x, y - 3, 676, y - 3, stroke=C.LINE, sw=1.2)
            y += 6
        u, first = v, True
        while u:
            w = t.str[u]
            assert i in _occ(w)
            for k, c in enumerate(w):
                s.cell(row.cx(i - len(w) + 1 + k) - size / 2, y, size, 28, c, 'soft' if first else 'warm', 16, 5)
            s.label(368, y + 14, f'讀完第 {i} 個字元，停在 {w}' if first else f'沿失配指標到 {w}', fs=15,
                    fill=C.V if first else C.O, anchor='start', fw=500)
            if w == 'a':
                times += 1
                s.pill(626, y + 14, f'a 第 {times} 次', 'ok', fs=14, h=26)
            rows.append(w)
            u, first = t.fail[u], False
            y += 36
    assert rows == ['a', 'b', 'ba', 'a', 'bab', 'ab', 'b'] and times == OUT[2]
    assert all(rows.count(w) == len(_occ(w)) for w in t.str if w)
    return s


def order():
    """累加的順序：由深到淺才會收齊。"""
    t = Scene('x').trie(WORDS)
    path, v = [], 3
    while v:
        path.append(v)
        v = t.fail[v]
    assert [t.str[v] for v in path] == ['bab', 'ab', 'b']
    s = Scene('失配鏈 bab、ab、b 的停留次數是 1、0、1。由深到淺累加時 b 得到 2，正確；由淺到深累加時 b 只有 1，少了 bab 的那一次')
    base = [0] * len(t)
    v = 0
    for ch in TEXT:
        v = t.go(v, ch)
        base[v] += 1
    xs = [150, 316, 482]
    for q, (title, seq) in enumerate((('由深到淺', path[:2]), ('由淺到深', path[:2][::-1]))):
        y, cnt, eq, add = 78 + q * 122, base[:], {}, {}
        ok = q == 0
        for turn, u in enumerate(seq):
            f = t.fail[u]
            eq[f] = f'{cnt[f]} + {cnt[u]} = {cnt[f] + cnt[u]}'
            add[u] = f'{"先" if turn == 0 else "再"}加 {cnt[u]}'
            cnt[f] += cnt[u]
        assert (cnt[path[2]] == len(_occ('b'))) == ok
        s.label(28, y, title, fs=16, fw=700, anchor='start', fill=C.G if ok else C.R)
        for k, u in enumerate(path):
            last = k == 2
            s.cell(xs[k] - 24, y - 24, 48, 48, t.str[u], ('okfill' if ok else 'badfill') if last else 'soft', 17, 24)
            if q == 0:
                s.label(xs[k], y - 42, f'深度 {len(t.str[u])}', fs=13, fill=C.MUTED)
            s.mono(xs[k], y + 42, eq.get(u, cnt[u]), fs=17, fw=700, fill=(C.G if ok else C.R) if last else C.INK)
            if not last:
                s.arrow(xs[k] + 30, y, xs[k + 1] - 30, y, stroke=C.O, sw=2.2, dash='5 4')
                s.label((xs[k] + xs[k + 1]) / 2, y - 15, add[u], fs=15, fill=C.O, fw=600)
        s.mark(536, y, ok, r=10)
        s.label(554, y, 'b 出現 2 次，正確' if ok else 'b 少算 1 次', fs=15, anchor='start', fw=600, fill=C.G if ok else C.R)
    return s


def run():
    """掃描字串、記錄停留次數，再由深到淺累加。"""
    s = Scene('掃描 aybabtu 時 a、b、ba、bab 各停留 1 次，由深到淺沿失配指標累加之後，bab 是 1 次，abc 是 0 次，a 是 2 次')
    t = _tree(s, '粗體數字：停留次數 counter')
    num = _tags(t, 0)
    row, cur, frame = _text(s)
    note, ans, turn = _panel(s, t)
    counter, seen, ends = [0] * len(t), set(), {v: [] for v in t}

    def paint(*hot):
        for u in t:
            t[u].style('on' if u in hot else 'pale' if u in seen else 'plain')
        for e in t.links.values():
            e.style('dim')

    def put(new=None):
        """更新節點旁的數字，剛改變的標成橙色。"""
        for u in t:
            num[u].set(text=counter[u], fill=C.O if u == new else C.INK if counter[u] and u else C.MUTED)

    paint(0)
    s.step('左邊是模式字串 bab、abc、a 的自動機，灰色虛線是失配指標，沒有畫出來的都指向根。深紫色是目前停留的節點，接著逐字讀右上角的字串。')
    text = {
        1: '讀入 a：走到節點 a，它的停留次數變成 1。紫框是目前節點代表的部分，也就是已讀部分的結尾。',
        2: '讀入 y：節點 a 與根都沒有 y 的子節點，所以停在根，根的次數變成 1。停留過的節點改成淺紫色。',
        3: '讀入 b：走到節點 b，次數變成 1。',
        4: '讀入 a：走到節點 ba，次數變成 1。字串在這裡同時以 a 結尾，但是節點 a 的次數沒有增加。',
        5: '讀入 b：走到節點 bab，次數變成 1。字串在這裡同時以 ab 與 b 結尾，它們的次數也沒有增加。',
        7: '讀入 t 與 u：都沒有節點接得上，兩次都停在根。掃描結束，每讀一個字元，恰好有一個節點的次數加 1。',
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
        counter[v] += 1
        seen.add(v)
        ends[v].append(i)
        assert TEXT[:i].endswith(t.str[v]) and all(TEXT[k:i] not in t.str for k in range(i - len(t.str[v])))
        paint(v)
        put(v)
        frame(i, len(t.str[v]))
        note.set(text=f'目前節點：{t.str[v] or "根"}')
        if i in text:
            s.step(text[i])
        else:
            s.phase(600)
    assert counter == [3, 1, 1, 1, 1, 0, 0] and sum(counter) == len(TEXT)

    # 由深到淺累加
    seq = t.order[::-1]
    assert seq == [3, 6, 2, 5, 1, 4]
    say = {
        3: '由最深的節點開始處理。bab 停留過 1 次，字串在同一個位置也以 ab 結尾，所以沿失配指標加給 ab：0 + 1 = 1。',
        6: 'abc 的次數是 0，它的失配指標指向根，加 0 不會改變任何次數。',
        2: 'ba 停留過 1 次，沿失配指標加給 a：1 + 1 = 2。第 5 步沒有算到的 a，在這裡補上。',
        5: 'ab 的次數是第 8 步由 bab 加過來的 1，再沿失配指標加給 b：1 + 1 = 2。bab 的停留因此也傳到了 b。',
        4: 'b 與 a 的失配指標都指向根，根的次數變成 3 + 2 + 2 = 7。根代表空字串，不是模式字串，這個次數用不到。',
    }
    turn.show()
    for u in seq:
        f = t.fail[u]
        both = (1, 4) if u == 4 else (u,)  # b 與 a 都加給根，合在同一步
        paint(*both)
        for w in seq:
            turn.pill_of[w].style('on' if w in both else 'pale' if seq.index(w) < seq.index(u) else 'plain')
        for c in row:
            c.style('idle')
        put()
        name = t.str[f] or '根'
        both_eq = f'{counter[0] - counter[1]} + {counter[1]}' if u == 4 else counter[f]
        note.set(text=f'{name} 的次數：{both_eq} + {counter[u]} = {counter[f] + counter[u]}'.replace('根 的', '根的'), fill=C.O)
        # 紫框是 u 的一次出現，橙色是在同一個位置結尾的 fail[u]
        if ends[u] and f:
            e, = ends[u]
            frame(e, len(t.str[u]))
            row.style(e - len(t.str[f]) + 1, e, 'warm')
        else:
            cur.hide()
        if f:
            t.link(u).style('warm')
            s.phase(800)
        assert not set(ends[f]) & set(ends[u])
        counter[f] += counter[u]
        ends[f] += ends[u]
        put(f if counter[u] else None)
        if counter[u] and f:
            t[f].style('warm')
        if u in say:
            s.step(say[u])
        else:
            s.phase(700)
    assert all(counter[u] == len(_occ(t.str[u])) and sorted(ends[u]) == _occ(t.str[u]) for u in t if u)
    assert counter[0] == len(TEXT)

    paint()
    put()
    for w in seq:
        turn.pill_of[w].style('pale')
    note.set(text='讀出結尾節點的次數', fill=C.INK3)
    for k, w in enumerate(WORDS):
        e = t.end[k]
        assert counter[e] == OUT[k]
        t[e].style('okfill' if counter[e] else 'dim')
        num[e].set(fill=C.G if counter[e] else C.MUTED)
        ans[k].text(counter[e]).style('ok' if counter[e] else 'plain')
    s.step('青色外圈是模式字串的結尾節點，累加後的次數就是答案：bab 出現 1 次，abc 出現 0 次，a 出現 2 次，與範例輸出相同。')
    return s
