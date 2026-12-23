"""把一堆長截圖依序塞進固定大小的版面，方便一次看多題。
用法：python pack.py <輸出前綴> <欄數> <高度> <寬度後綴> <資料夾> <題號…>
桌機：pack.py $T/w 3 2400 1300 $T <題號…>；手機：pack.py $T/m 6 2400 390 $T <題號…>（T=$CSES_TMP/shot<NN>）"""
import sys, os
from PIL import Image, ImageDraw
pre, ncol, H, suf, folder, ids = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6:]
cols, cur, y = [], None, 0
ims = [(i, Image.open(os.path.join(folder, f'{i}_{suf}.png')).convert('RGB')) for i in ids]
W = max(im.width for _, im in ims)
def new():
    global cur, y
    cur = Image.new('RGB', (W, H), (200, 200, 205)); cols.append(cur); y = 0
new()
for name, im in ims:
    if y and H - y < 260: new()
    ImageDraw.Draw(cur).text((4, y + 2), '== ' + name, fill=(150, 0, 0)); y += 16
    top = 0
    while top < im.height:
        if H - y < 60: new()
        h = min(im.height - top, H - y)
        cur.paste(im.crop((0, top, im.width, top + h)), (0, y))
        top += h; y += h + 10
for k in range(0, len(cols), ncol):
    part = cols[k:k + ncol]
    page = Image.new('RGB', (len(part) * (W + 12) + 12, H + 20), (120, 120, 130))
    for j, c in enumerate(part):
        page.paste(c, (12 + j * (W + 12), 10))
    f = f'{pre}{k // ncol + 1}.png'; page.save(f); print(f, page.size)
