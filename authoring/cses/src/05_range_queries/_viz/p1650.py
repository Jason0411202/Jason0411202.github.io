import os
import sys

from viz import *

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1646 import N, QS, X, _cancel, _prefix, _run  # noqa: E402  陣列、查詢與畫法都與題目 1646 相同

P = _prefix(lambda u, v: u ^ v)
OUT = [3, 0, 6, 4]
assert [P[b] ^ P[a - 1] for a, b in QS] == OUT


def cancel():
    s = Scene('前 4 個數的 XOR 總和 0 與前 1 個數的 XOR 總和 3 再做一次 XOR：第 1 個數出現兩次而抵銷，剩下 2、4、5 的 XOR 總和 3')
    a, b = QS[0]
    q = _cancel(s, P, ' XOR 總和', 'XOR', 'XOR 之後', P[b] ^ P[a - 1])
    left = X[a - 1:b]
    r = 0
    for v in left:
        r ^= v
    assert r == P[b] ^ P[a - 1] == 3
    # 右側把剩下的數寫成二進位，逐位元對齊
    x0, w, gap = q.cx(7) + 50, 32, 4
    s.line(x0 - 50, 78, x0 - 50, 256, stroke=C.LINE2, dash='4 5')
    s.label(x0 + (3 * (w + gap) - gap) / 2 - 12, 248, '寫成二進位驗算', fs=14, fill=C.INK3, fw=500)
    for k, v in enumerate([*left, r]):
        last = k == len(left)
        y = 200 if last else 86 + k * 32
        s.mono(x0 - 14, y + 14, v, fs=17, fw=700, anchor='end', fill=C.G if last else C.INK3)
        for j, bit in enumerate(f'{v:03b}'):
            s.cell(x0 + j * (w + gap), y, w, 28, bit, ('okfill' if bit == '1' else 'ok') if last else 'soft' if bit == '1' else 'dim', 16, 4)
    s.line(x0 - 28, 184, x0 + 3 * (w + gap), 184, stroke=C.INK3, sw=1.8)
    return s


def run():
    s = Scene('範例的 XOR 前綴由左往右逐格填入，再依序回答 [2, 4]、[5, 6]、[1, 8]、[3, 3] 四筆查詢，答案是 3、0、6、4')
    f = lambda a, b: P[b] ^ P[a - 1]
    add = lambda i: f'{P[i - 1]} XOR {X[i - 1]} = {P[i]}'
    sub = lambda a, b: f'{P[b]} XOR {P[a - 1]} = {f(a, b)}'
    _run(s, P, f, [
        '上排是範例的 8 個數，下排的 `prefix[i]` 要存前 i 個數的 XOR 總和，`prefix[0]` 先填入 0。右側是四筆查詢。',
        f'i = 1：橙色是新填入的格子，由左邊一格的 {P[0]} 與第 1 個數 {X[0]} 做 XOR，得到 {P[1]}。算式的第二行是同一個算式的二進位。',
        f'i = 2：左邊一格的 {P[1]} 與第 2 個數 {X[1]} 做 XOR。011 與 010 只有最右邊的位元不同，得到 001，也就是 {P[2]}。',
        f'其餘各格依同樣的方式由左往右填入：{add(3)}、{add(4)}，一直到 {add(8)}。',
        f'查詢 [2, 4]：紫色的 `prefix[4]` 與紅色的 `prefix[1]` 做 XOR，紅色的數抵銷，剩下淺紫色的三個數，輸出 {sub(2, 4)}。',
        f'查詢 [5, 6]：紅色的前 4 個數抵銷。剩下的兩個 1 也互相抵銷，輸出 {sub(5, 6)}。',
        f'查詢 [1, 8]：a = 1，左邊沒有要抵銷的數。與 `prefix[0]` = {P[0]} 做 XOR 不會改變數值，輸出 {sub(1, 8)}。',
        f'查詢 [3, 3]：前 2 個數抵銷，剩下第 3 個數，輸出 {sub(3, 3)}。'],
         signs=('XOR', 'XOR'), fmts=(str, lambda v: f'{v:03b}'), slot=3)
    return s
