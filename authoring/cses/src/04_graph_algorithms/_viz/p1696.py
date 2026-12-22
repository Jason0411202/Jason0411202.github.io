from viz import *

N, M = 3, 2
PAIRS = [(1, 1), (1, 2), (2, 1), (3, 1)]
ADJ = {a: [b for x, b in PAIRS if x == a] for a in range(1, N + 1)}


def _hungarian():
    """與 AC 程式相同的匈牙利演算法。逐位男生回傳（檢查的紀錄, 是否成功, 完成後的 match）。
    檢查的紀錄是 (男生, 女生, 結果)，結果是 '看過'、'空' 或原本舞伴的編號。"""
    match, rounds = {b: 0 for b in range(1, M + 1)}, []
    for a in range(1, N + 1):
        vis, log = set(), []

        def dfs(x):
            for b in ADJ[x]:
                if b in vis:
                    log.append((x, b, '看過'))
                    continue
                vis.add(b)
                log.append((x, b, match[b] or '空'))
                if match[b] == 0 or dfs(match[b]):
                    match[b] = x
                    return True
            return False

        ok = dfs(a)
        rounds.append((log, ok, dict(match)))
    return rounds


ROUNDS = _hungarian()
assert [r[1] for r in ROUNDS] == [True, True, False]
assert ROUNDS[0][0] == [(1, 1, '空')]
assert ROUNDS[1][0] == [(2, 1, 1), (1, 1, '看過'), (1, 2, '空')]
assert ROUNDS[2][0] == [(3, 1, 2), (2, 1, '看過')]
assert ROUNDS[2][2] == {1: 2, 2: 1}


def _names(ns):
    return {v: ('男' if v[0] == 'a' else '女') + v[1:] for v in ns}


def run():
    """範例推演：替三位男生找舞伴，第二位需要讓第一位改配。"""
    s = Scene('依序替男 1、男 2、男 3 找舞伴：男 1 先配女 1；男 2 也要女 1，於是男 1 改配女 2；男 3 找不到舞伴，最後是 2 對')
    pos = {'a1': (40, 50), 'a2': (40, 140), 'a3': (40, 230), 'b1': (270, 95), 'b2': (270, 185)}
    g = s.graph(pos, [(f'a{a}', f'b{b}') for a, b in PAIRS], r=25, fs=16, edge='ink', names=_names(pos))
    E = lambda a, b: g.edge(f'a{a}', f'b{b}')
    tag = {b: g.tag(f'b{b}', '', side='right', fs=14, color=C.O, mono=False, d=5) for b in (1, 2)}
    total = s.var(520, 40, '配對數', 0, w=52, h=40, fs=19, namew=0)
    s.legend(390, 112, [('ok', '目前的舞伴')], fs=14)
    s.legend(390, 142, [('soft', '想要配成一對')], fs=14)
    s.legend(390, 172, [('warm', '檢查能不能改配')], fs=14)
    s.label(40, 311, '走過的人', fs=15, fw=600, fill=C.INK3)
    path = s.queue(92, 286, 4, w=58, h=36, gap=8, fs=16)
    s.step('左邊是男生，右邊是女生，線代表願意一起跳舞。每個人最多只能有一位舞伴，目標是選出最多條線。依序替每位男生找舞伴。')

    def start(a):
        for t in tag.values():
            t.set(text='')
        while len(path):
            path.pop()
        g[f'a{a}'].style('on')
        path.push(f'a{a}', f'男{a}')

    def seen(b):
        tag[b].set(text='已檢查')

    start(1)
    s.phase(500)
    E(1, 1).style('on')
    seen(1)
    path.push('b1', '女1')
    s.phase(600)
    E(1, 1).style('ok')
    g['a1'].style('ok')
    g['b1'].style('ok')
    total.set(1)
    s.step('替男 1 找舞伴。先檢查女 1，她還沒有舞伴，直接配成一對，綠線就是目前選的線。')

    start(2)
    s.phase(500)
    E(2, 1).style('on')
    path.push('b1', '女1')
    seen(1)
    s.phase(600)
    E(1, 1).style('warm')
    g['a1'].style('warm')
    path.push('a1', '男1', style='warm')
    s.step('替男 2 找舞伴。他只願意與女 1 跳舞，但女 1 的舞伴已經是男 1（橙線），所以接著檢查男 1 能不能改配別人。')

    E(1, 2).style('on')
    path.push('b2', '女2')
    seen(2)
    s.step('男 1 願意的女 1 這一輪已經檢查過，略過；下一位女 2 沒有舞伴，可以改配。走過的人依序是男 2、女 1、男 1、女 2。')

    E(1, 2).style('ok')
    g['b2'].style('ok')
    E(1, 1).style('ink')
    g['a1'].style('ok')
    s.phase(700)
    E(2, 1).style('ok')
    g['a2'].style('ok')
    total.set(2)
    s.step('男 1 改配女 2，女 1 就空出來配給男 2。走過的三條線全部反轉：原本選的線不選，原本沒選的線改選，配對數變成 2。')

    start(3)
    s.phase(500)
    E(3, 1).style('on')
    path.push('b1', '女1')
    seen(1)
    s.phase(600)
    E(2, 1).style('warm')
    g['a2'].style('warm')
    path.push('a2', '男2', style='warm')
    s.step('替男 3 找舞伴。「已檢查」的標記先全部清除。他只願意與女 1 跳舞，女 1 的舞伴是男 2，檢查男 2 能不能改配別人。')

    E(3, 1).style('bad')
    g['a3'].style('bad')
    s.step('男 2 只願意與女 1 跳舞，而女 1 這一輪已經檢查過。沒有其他人可以檢查，男 3 找不到舞伴，原本的配對不變。')

    start(3)
    path.pop()
    E(2, 1).style('ok')
    g['a2'].style('ok')
    E(3, 1).style('idle')
    E(1, 1).style('idle')
    g['a3'].style('dim')
    total.set(style='okfill')
    s.step('三位男生都處理完，輸出 2 對：男 2 與女 1、男 1 與女 2。範例輸出的是男 1 與女 2、男 3 與女 1，同樣是 2 對。')
    return s


def flip():
    """增廣路徑反轉前後：選的線由 2 條變成 3 條。"""
    s = Scene('一條經過六個人的增廣路徑。反轉之前選了 2 條線，兩端的人沒有舞伴；反轉之後選了 3 條線，每個人都有舞伴')
    ids = ['a1', 'b1', 'a2', 'b2', 'a3', 'b3']
    edges = list(zip(ids, ids[1:]))
    chosen = {e: i % 2 == 1 for i, e in enumerate(edges)}
    for row, (name, on) in enumerate((('反轉前', chosen), ('反轉後', {e: not v for e, v in chosen.items()}))):
        y = 30 + 104 * row
        g = s.graph({v: (118 + 96 * i, y) for i, v in enumerate(ids)}, edges, r=23, fs=16, edge='idle', names={v: '男' if v[0] == 'a' else '女' for v in ids})
        s.label(66, y, name, fs=17, fw=700, anchor='end')
        for e in edges:
            if on[e]:
                g.edge(*e).style('ok')
        for v in ids:
            mate = [e for e in edges if on[e] and v in e]
            assert len(mate) == (0 if row == 0 and v in (ids[0], ids[-1]) else 1)
            g[v].style('ok' if mate else 'plain')
            if not mate:
                g.tag(v, '沒有舞伴', side='down', fs=14, color=C.MUTED, mono=False, d=16)
        k = sum(on.values())
        s.label(640, y, f'{k} 對', fs=18, fw=700, fill=C.G if row else C.INK, anchor='start')
    return s


def stuck():
    """男 3 搜尋失敗時走過的人圈在一起，圈內兩位男生只能配一位女生。"""
    s = Scene('替男 3 搜尋時走過女 1 與她的舞伴男 2。圈內的男 2 與男 3 都只願意與圈內的女 1 跳舞；圈外是男 1 與女 2')
    s.rect(0, 0, 296, 196, fill=C.PAPER2, stroke=C.LINE2, sw=1.6, rx=24)
    pos = {'a3': (52, 52), 'a2': (52, 144), 'b1': (236, 98), 'a1': (424, 98), 'b2': (600, 98)}
    g = s.graph(pos, [(f'a{a}', f'b{b}') for a, b in PAIRS], r=25, fs=16, edge='ink', names=_names(pos))
    match = ROUNDS[2][2]
    for b, a in match.items():
        g.edge(f'a{a}', f'b{b}').style('ok')
        g[f'a{a}'].style('ok')
        g[f'b{b}'].style('ok')
    g['a3'].style('bad')
    # 圈內：從男 3 出發走過的女生，以及她們的舞伴；圈內男生願意的女生都在圈內
    girls = {b for _, b, _ in ROUNDS[2][0]}
    boys = {3} | {match[b] for b in girls}
    assert boys == {2, 3} and girls == {1} and all(b in girls for a in boys for b in ADJ[a])
    s.label(148, 224, '圈內：2 位男生，1 位女生', fs=16, fw=700)
    s.label(148, 250, '至少 1 位男生沒有舞伴', fs=16, fill=C.R, fw=600)
    s.label(512, 224, '圈外', fs=16, fw=700, fill=C.INK3)
    s.legend(410, 250, [('ok', '目前的舞伴')], fs=14)
    return s
