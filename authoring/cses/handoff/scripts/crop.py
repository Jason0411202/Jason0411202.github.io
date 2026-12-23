"""把過長的檢查圖切成幾段。用法：python crop.py <圖> <段數> [x0 x1]"""
import sys
from PIL import Image
f, n = sys.argv[1], int(sys.argv[2])
im = Image.open(f); H = im.height
x0, x1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, im.width)
step = H / n
for i in range(n):
    a, b = max(0, int(i * step) - 20), min(H, int((i + 1) * step) + 20)
    out = f[:-4] + f'_c{i+1}.png'
    im.crop((x0, a, x1, b)).save(out); print(out, im.crop((x0, a, x1, b)).size)
