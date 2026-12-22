from itertools import permutations

from viz import *

MOD = 10 ** 9 + 7
S = 'aabac'


def _groups(word):
    """把相同的字母編號後列出全部排列，依拿掉編號後的字串分組。"""
    seen, toks = {}, []
    for ch in word:
        seen[ch] = seen.get(ch, 0) + 1
        toks.append((ch, seen[ch]))
    out = {}
    for p in permutations(toks):
        out.setdefault(''.join(ch for ch, _ in p), []).append(p)
    return out, seen


class _Word:
    """一列字元格。nums[i] 是第 i 個字元右下角的編號，None 表示不編號。"""

    def __init__(self, parent, x, y, word, nums, w=30, h=26, gap=4, fs=17, nfs=13, styles=None, colors=None):
        self.g = parent.g(x, y)
        self.w, self.cells, self.nums = w, [], []
        for i, ch in enumerate(word):
            c = self.g.cell(i * (w + gap), 0, w, h, ch, (styles or {}).get(ch, 'idle'), fs=fs, rx=5)
            self.cells.append(c)
            if nums[i] is None:
                continue
            c.t.set(x=w / 2 - 4)
            self.nums.append((c, c.g.mono(w / 2 + 7, h / 2 + 5, nums[i], fs=nfs, fill=(colors or {}).get(ch, C.O), fw=700)))

    def number(self, on):
        for c, n in self.nums:
            n.show() if on else n.hide()
            c.t.set(x=self.w / 2 - (4 if on else 0))
        return self

    def style(self, name, only=None):
        for c in self.cells:
            if only is None or c.t.text in only:
                c.style(name)
        return self


def run():
    groups, seen = _groups(S)
    total = sum(len(v) for v in groups.values())
    words = [S] + sorted(w for w in groups if w != S)
    per = math.factorial(seen['a'])
    assert total == 120 and per == 6 and len(words) == 20 and all(len(v) == per for v in groups.values())
    s = Scene('aabac 的三個 a 編號後共有 120 種排列，排成 20 直行、每行 6 格。拿掉編號後同一直行的 6 格都是同一個字串，合併成 1 格，剩下 20 個相異字串')
    x0, y0, dy, gx, pw, sw = 20, 74, 32, 238, 22, 18
    top = _Word(s, x0, 0, S, [1, 2, None, 3, None], w=38, h=38, gap=5, fs=20, nfs=15, styles={'a': 'soft'})
    head = s.label(gx, 19, '5 個相異字元：5 × 4 × 3 × 2 × 1 = 120 種排列', fs=16, fw=600, anchor='start')
    rows = []
    for r, p in enumerate(sorted(groups[S])):
        assert [ch for ch, _ in p] == list(S)
        w = _Word(s, x0, y0 + r * dy, S, [k if ch == 'a' else None for ch, k in p], styles={'a': 'soft'})
        ln = s.line(x0 + 172, y0 + r * dy + 13, gx - 6, y0 + r * dy + 13, stroke=C.V, sw=1.6, dash='3 4')
        rows.append((w, ln))
        if r:
            w.g.hide()
            ln.hide()
    assert [n.text for _, n in rows[0][0].nums] == ['1', '2', '3']
    first, rest = [], []
    for k, w in enumerate(words):
        c = s.cell(gx + k * pw, y0, sw, 26, w, 'idle', fs=15, rx=4)
        c.t.hide()
        first.append(c)
        rest.append([s.rect(gx + k * pw, y0 + r * dy, sw, 26, fill=C.PAPER, stroke=C.LINE, sw=1.2, rx=4) for r in range(1, per)])
    foot = s.label(gx, y0 + 6 * dy + 12, '每個小方格是一種排列，共 120 格', fs=15, fill=C.MUTED, anchor='start')
    chain = _chain(s, y0 + 116, seen, total, len(words))
    first[0].style('on')
    s.step('先把三個 a 編號為 1、2、3，5 個字元就都不同，共有 120 種排列。每個小方格代表一種排列，例如紫色這一格是左邊的 a₁ a₂ b a₃ c。')
    for r in range(1, per):
        s.phase(330)
        w, ln = rows[r]
        w.g.show()
        ln.show()
        rest[0][r - 1].set(fill=C.V, stroke=C.V)
    foot.set(text='拿掉編號後相同的排列，放在同一直行')
    s.step('同一直行放的是拿掉編號後相同的排列。第 1 行的 6 格，b 與 c 的位置都一樣，只有三個 a 的編號順序不同，恰好 3! = 6 種。')
    top.number(False)
    head.set(text='拿掉編號後，三個 a 沒有差別')
    for w, _ in rows:
        w.number(False)
    s.phase(700)
    for w, ln in rows[1:]:
        w.style('warm')
        ln.set(stroke=C.O)
    for q in rest[0]:
        q.set(fill=C.OL, stroke=C.O)
    s.step('拿掉編號後，這 6 格都是同一個字串 aabac。同一個字串被計算了 6 次，橙色的 5 格是多算的。')
    for r, (w, ln) in enumerate(rows[1:], 1):
        w.g.move(y=y0)
        ln.set(y1=y0 + 13, y2=y0 + 13)
        rest[0][r - 1].set(y=y0)
    s.phase(700)
    for r, (w, ln) in enumerate(rows[1:], 1):
        w.g.hide()
        ln.hide()
        rest[0][r - 1].hide()
    rows[0][0].style('ok')
    rows[0][1].set(stroke=C.G)
    first[0].style('okfill')
    foot.set(text='第 1 行的 6 格合併成 1 格')
    s.step('把這 6 格合併成 1 格，aabac 只計算 1 次。')
    foot.set(text='其餘 19 行也各有 6 格')
    for k in range(1, len(words)):
        for r in range(1, per):
            rest[k][r - 1].set(fill=C.OL, stroke=C.O)
    s.phase(900)
    for k in range(1, len(words)):
        for r in range(1, per):
            rest[k][r - 1].set(y=y0)
    s.phase(800)
    for k in range(1, len(words)):
        for q in rest[k]:
            q.hide()
        first[k].style('okfill')
    foot.set(text='120 格合併成 120 / 6 = 20 格', y=y0 + 48)
    s.step('其餘的字串也一樣：三個編號放進三個 a 的位置，都有 6 種放法。每一直行都由 6 格合併成 1 格，剩下 120 / 6 = 20 格。')
    rows[0][0].g.hide()
    rows[0][1].hide()
    foot.hide()
    s.phase(300)
    cw, ch = 60, 34
    for k, c in enumerate(first):
        c.move(x0 + k % 10 * (cw + 6), y0 - 6 + k // 10 * (ch + 8)).resize(cw, ch).style('ok')
    s.phase(700)
    head.set(text='20 個相異字串')
    for c in first:
        c.t.show()
    s.step('這 20 格就是 20 個相異字串，每個字串恰好出現一次。')
    for c in chain[:-2]:
        c.show()
    s.phase(900)
    for c in chain[-2:]:
        c.show()
    s.step('程式對 26 個字母都除以出現次數的階乘。b、c 各出現 1 次，其餘字母出現 0 次，1! 與 0! 都是 1，不影響結果。答案是 20，與範例的輸出相同。')
    return s


def _chain(s, y, seen, total, ans):
    """120 ÷ 3! ÷ 1! ÷ 1! ÷ 0! = 20 的算式，初始為隱藏。"""
    items = [('5!', total, 'soft', 66), ('a：3!', math.factorial(seen['a']), 'warm', 88), ('b：1!', math.factorial(seen['b']), 'idle', 88),
             ('c：1!', math.factorial(seen['c']), 'idle', 88), ('其餘 23 個：0!', 1, 'idle', 124), ('答案', ans, 'okfill', 66)]
    v = total
    for _, d, _, _ in items[1:-1]:
        assert v % d == 0
        v //= d
    assert v == ans == 20
    out, x = [], 20
    for k, (name, val, style, w) in enumerate(items):
        if k:
            op = '=' if k == len(items) - 1 else '÷'
            out.append(s.mono(x + 13, y + 40, op, fs=18, fill=C.INK3))
            x += 26
        g = s.g(x, y)
        g.label(w / 2, 8, name, fs=14, fill=C.MUTED)
        g.cell(0, 20, w, 40, val, style, fs=18)
        out.append(g)
        x += w
    for g in out:
        g.hide()
    return out


def letters():
    word = 'ababb'
    groups, seen = _groups(word)
    a, b = math.factorial(seen['a']), math.factorial(seen['b'])
    ps = groups[word]
    assert len(ps) == a * b == 12 and all(len(v) == 12 for v in groups.values()) and len(groups) == 120 // 12 == 10
    s = Scene('ababb 的編號方式：a 的兩個編號有 2 種放法，b 的三個編號有 6 種放法，兩者互不影響，共 2 × 6 = 12 種，拿掉編號後都是同一個字串')
    order = sorted({tuple(k for ch, k in p if ch == 'a') for p in ps}), sorted({tuple(k for ch, k in p if ch == 'b') for p in ps})
    x0, y0, cw, dy = 112, 44, 160, 34
    for j, oa in enumerate(order[0]):
        for i, ob in enumerate(order[1]):
            ia, ib = iter(oa), iter(ob)
            nums = [next(ia) if ch == 'a' else next(ib) for ch in word]
            assert tuple(zip(word, nums)) in ps
            _Word(s, x0 + j * (cw + 16), y0 + i * dy, word, nums, w=29, h=28, gap=4, fs=17, nfs=13,
                  styles={'a': 'pale', 'b': 'idle'}, colors={'a': C.V, 'b': C.T})
    right = x0 + 2 * cw + 16
    s.brace(x0, right, y0 - 8, 'a 的編號有 2! = 2 種', down=False, color=C.V, fs=15, fw=600)
    ym, yb = y0 + 3 * dy - 3, y0 + 6 * dy - 6
    s.path(f'M{x0 - 8} {y0} h-8 V{yb} h8', stroke=C.T, sw=1.4, join='round')
    s.label(x0 - 24, ym - 11, 'b 的編號', fs=15, fill=C.T, fw=600, anchor='end')
    s.label(x0 - 24, ym + 11, '3! = 6 種', fs=15, fill=C.T, fw=600, anchor='end')
    s.arrow(right + 12, ym, right + 48, ym, stroke=C.G, sw=2.2, head=9)
    xr = right + 62
    s.label(xr, ym - 40, '拿掉編號後都是', fs=15, anchor='start', fill=C.INK3)
    _Word(s, xr, ym - 18, word, [None] * 5, w=29, h=34, gap=4, fs=18).style('ok')
    s.label(xr, ym + 38, '同一個字串計算了', fs=15, anchor='start', fill=C.INK3)
    s.label(xr, ym + 62, '2! × 3! = 12 次', fs=16, anchor='start', fw=700, fill=C.O)
    return s
