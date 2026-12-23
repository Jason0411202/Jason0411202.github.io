"""把總覽各區塊的截圖由上而下排進固定高度的欄。用法：python3 ovpack.py <資料夾> <寬度> <欄數> <高度> <輸出前綴>"""
import glob, os, sys
from PIL import Image, ImageDraw
d, w, cols, h, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
fs = sorted(glob.glob(f'{d}/c*_{w}.png'))
ims = [(os.path.basename(f), Image.open(f).convert('RGB')) for f in fs]
cw = max(i.width for _, i in ims) + 10
strips = []
for n, im in ims:
    y = 0
    while y < im.height:
        strips.append((n, im.crop((0, y, im.width, min(im.height, y + h - 24)))))
        y += h - 24
pages, col, y = [], cols, 0
for n, im in strips:
    if col >= cols or (y + im.height + 24 > h and y > 0):
        if col < cols:
            col += 1
            y = 0
        if col >= cols:
            pages.append(Image.new('RGB', (cw * cols, h), (120, 120, 130)))
            col, y = 0, 0
    pages[-1].paste(im, (col * cw + 5, y + 18))
    ImageDraw.Draw(pages[-1]).text((col * cw + 6, y + 3), n, fill=(255, 255, 255))
    y += im.height + 24
for i, p in enumerate(pages, 1):
    p.save(f'{out}{i}.png')
    print(f'{out}{i}.png', p.size)
