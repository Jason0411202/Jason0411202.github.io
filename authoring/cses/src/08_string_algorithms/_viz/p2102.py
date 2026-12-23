"""2102 Finding Patterns：AC 自動機。失配指標由淺到深計算，掃描一次，再把標記由深到淺沿失配指標傳遞。"""
from viz import C, Scene, tw

TEXT = 'aybabtu'
WORDS = ['bab', 'abc', 'ayba']
OUT = ['YES', 'NO', 'YES']
BEND = {5: 0, 2: 0, 8: -34, 3: 26, 9: 30}


def _name(w):
    return w or '空字串'


def _tree(s, x=60, y=40, dx=120, dy=74):
    return s.trie(WORDS, x, y, dx=dx, dy=dy, r=21, fs=14, bend=BEND, right=(1, 2, 3))


def fail():
    """由淺到深算出失配指標。"""
    s = Scene('bab、abc、ayba 建成的 Trie 共 10 個節點，依深度由淺到深求出失配指標：ab 指向 b、ba 指向 a、ayb 指向 b、bab 指向 ab、ayba 指向 ba，其餘指向根')
    t = _tree(s)
    x = 372
    s.legend(x, 30, [('on', '正在處理的節點'), ('warm', '查看的節點')], gap=18)
    rows = {}
    for k, v in enumerate(t.order):
        yy = 66 + k * 33
        rows[v] = (s.mono(x + 40, yy, t.str[v], fs=16, fw=600, anchor='end', fill=C.FAINT), s.mono(x + 50, yy, '', fs=16, anchor='start', fill=C.INK3))
    s.step('三個模式字串建成的 Trie：節點裡是它代表的字串，旁邊的小字是編號，青色外圈是模式字串的結尾。右側由淺到深列出各節點，等待填入失配指標。')

    def paint(*hot):
        for v in t:
            t[v].style('on' if v in hot else 'plain')
        for e in t.links.values():
            e.style('dim')
        for v in t.order:
            rows[v][0].set(fill=C.INK if v in hot or rows[v][1].text else C.FAINT)

    def setf(v, text):
        f = t.fail[v]
        assert t.str[v].endswith(t.str[f]) and len(t.str[f]) < len(t.str[v])
        assert all(t.str[v][k:] not in t.str for k in range(1, len(t.str[v]) - len(t.str[f])))
        rows[v][1].set(text=text, fill=C.O if f else C.MUTED)
        if f:
            t.link(v).style('warm')

    paint(4, 1)
    for v in (4, 1):
        setf(v, '→ 根')
    s.step('深度 1 的 a、b：去掉第一個字元就是空字串，所以失配指標都指向根。指向根的指標不畫出來，圖才不會太亂。')
    text = {
        5: 'ab 是 a 接上 b。a 的失配指標是根，根有 b 的子節點，所以 ab 的失配指標指向節點 b。橙色虛線就是失配指標。',
        7: 'ay 是 a 接上 y。a 的失配指標是根，根沒有 y 的子節點，所以 ay 的失配指標是根。',
        2: 'ba 是 b 接上 a。b 的失配指標是根，根有 a 的子節點，所以 ba 的失配指標指向節點 a。',
        6: 'abc 是 ab 接上 c。ab 的失配指標是 b，b 沒有 c 的子節點；再看 b 的失配指標，也就是根，同樣沒有 c，所以指向根。',
        8: 'ayb 是 ay 接上 b。ay 的失配指標是根，根有 b 的子節點，所以 ayb 的失配指標指向節點 b。',
        3: 'bab 是 ba 接上 b。ba 的失配指標是 a，a 有 b 的子節點，所以 bab 的失配指標指向節點 ab。',
        9: 'ayba 是 ayb 接上 a。ayb 的失配指標是 b，b 有 a 的子節點，所以 ayba 的失配指標指向節點 ba。',
    }
    assert t.order == [4, 1, 5, 7, 2, 6, 8, 3, 9]
    for v in t.order[2:]:
        p, c = t.par[v], t.str[v][-1]
        paint(v)
        u, look = t.fail[p], []
        while True:
            look.append(u)
            if c in t.kid[u] or u == 0:
                break
            u = t.fail[u]
        for w in look:
            t[w].style('warm')
        assert t.fail[v] == t.kid[u].get(c, 0)
        s.phase(700)
        setf(v, '→ ' + (t.str[t.fail[v]] or '根'))
        s.step(text[v])
    paint()
    for e in t.links.values():
        e.style('warm')
    s.step('全部完成。每個節點的失配指標，都指向它的真後綴中，最長且出現在 Trie 上的那一個。')
    return s


def scan():
    """掃描字串，標記停留過的節點，再由深到淺傳遞。"""
    s = Scene('掃描 aybabtu 時依序停在 a、ay、ayb、ayba、bab、根、根；標記再沿失配指標傳給 ba、ab、b，bab 與 ayba 出現過，abc 沒有出現')
    t = _tree(s, y=106)
    for v in t.order:
        if t.fail[v]:
            t.link(v).style('dim')
    size, gap, x = 34, 5, 366
    row = s.arr(x, 40, list(TEXT), first=1, size=size, gap=gap, fs=17)
    cur = s.rect(x, 36, 10, size + 8, fill='none', stroke=C.V, sw=2.6, rx=9, op=0)
    note = s.label(x, 122, '', fs=15, fill=C.INK3, anchor='start')
    s.label(x, 166, '模式字串', fs=13, fill=C.MUTED, anchor='start')
    ans = []
    for k, w in enumerate(WORDS):
        yy = 194 + k * 36
        s.mono(x, yy, w, fs=17, fw=600, anchor='start')
        ans.append(s.pill(x + 92, yy, '', 'plain', w=58, h=26, mono=True, fs=14))
    seen, v = [False] * len(t), 0

    def paint(hot=None, extra=()):
        for u in t:
            t[u].style('on' if u == hot else 'pale' if seen[u] else 'plain')
        for u, e in t.links.items():
            e.style('warm' if u in extra else 'dim')

    def frame(i, L):
        if L == 0:
            cur.hide()
        else:
            cur.set(x=row.cx(i - L + 1) - size / 2 - 4, width=L * (size + gap) - gap + 8).show()

    paint(0)
    s.step('灰色虛線是算好的失配指標，接著掃描右上角的字串。深紫色是目前停留的節點，字串上的紫框是它代表的部分。一開始停在根，也就是空字串。')
    text = {
        1: '讀入 a：根有 a 的子節點，走到節點 a。停留過的節點都標記成淺紫色。',
        2: '讀入 y：節點 a 有 y 的子節點，走到 ay。',
        3: '讀入 b：節點 ay 有 b 的子節點，走到 ayb。',
        4: '讀入 a：節點 ayb 有 a 的子節點，走到 ayba。這是模式字串 ayba 的結尾節點。',
        5: '讀入 b：ayba 沒有 b 的子節點。沿失配指標退到 ba，再往下走到 bab，紫框左端往右縮，仍是已讀字串的後綴。',
        6: '讀入 t：bab、ab、b、根依序都沒有 t 的子節點，回到根，紫框變成空的。',
        7: '讀入 u：根沒有 u 的子節點，留在根。掃描結束，停留過的節點是 a、ay、ayb、ayba、bab 與根。',
    }
    path = []
    for i, ch in enumerate(TEXT, 1):
        row[i].style('soft')
        chain, u = [v], v
        while u and ch not in t.kid[u]:
            u = t.fail[u]
            chain.append(u)
        if len(chain) > 1:
            for a, b in zip(chain, chain[1:]):
                paint(b, [a] if t.fail[a] else [])
                frame(i - 1, len(t.str[b]))
                s.phase(750 if i == 5 else 420)
        v = t.go(v, ch)
        assert v == t.kid[u].get(ch, 0)
        seen[v] = True
        path.append(v)
        paint(v, chain[:-1] if i == 5 else [])
        frame(i, len(t.str[v]))
        note.set(text=f'目前節點：{_name(t.str[v]) if v else "根"}')
        assert TEXT[:i].endswith(t.str[v]) and all(TEXT[k:i] not in t.str for k in range(i - len(t.str[v])))
        s.step(text[i])
    assert path == [4, 7, 8, 9, 3, 0, 0]
    # 由深到淺傳遞標記
    cur.hide()
    for c in row:
        c.style('idle')
    note.set(text='由深到淺傳遞標記')
    paint()
    order = t.order[::-1]
    assert order == [9, 3, 8, 6, 2, 7, 5, 1, 4]
    say = {
        9: '接著由深到淺傳遞標記。ayba 有標記，它的失配指標指向 ba，所以 ba 也標記：讀完 ayba 的時候，字串同時以 ba 結尾。',
        3: 'bab 有標記，把標記傳給 ab。',
        8: 'ayb 有標記，把標記傳給 b。',
        6: 'abc 沒有標記，不傳遞。其餘的 ba、ay、ab、b、a 再往回傳，沒有新增標記。',
    }
    for u in order:
        if u not in say:
            assert not seen[u] or seen[t.fail[u]]
            continue
        f = t.fail[u]
        if seen[u]:
            assert not seen[f]
            paint(None, [u])
            t[u].style('soft')
            s.phase(600)
            seen[f] = True
            paint(None, [u])
            t[u].style('soft')
            t[f].style('warm')
        else:
            paint()
            t[u].style('bad')
        s.step(say[u])
    real = [w in TEXT for w in WORDS]
    paint()
    for k, w in enumerate(WORDS):
        e = t.end[k]
        assert seen[e] == real[k] and (OUT[k] == 'YES') == real[k]
        t[e].style('okfill' if real[k] else 'bad')
        ans[k].text(OUT[k]).style('ok' if real[k] else 'bad')
    assert {t.str[u] for u in t if seen[u]} == {w for w in t.str if w in TEXT}
    note.set(text='看結尾節點有沒有標記')
    s.step('bab 與 ayba 的結尾節點有標記，輸出 YES；abc 的結尾節點沒有標記，輸出 NO，與範例輸出相同。')
    return s
