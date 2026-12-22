"""실사 재료 만들기: 러너 누끼·실루엣, 시계 180, 3D 이모지. (색 칸 그래픽 대신 신발 추천 게시물 스타일)
사용: python source/make_photos.py <이모지가 든 신발 추천 1장 프레임 PNG>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT = Path(__file__).resolve().parent.parent
P, F = ROOT / 'assets/photos', ROOT / 'assets/fig'
L = Image.LANCZOS


def background(rgb, thr):
    """가장자리에서 이어진 흰 배경만 0, 나머지 255."""
    m = Image.fromarray(((np.array(rgb).min(2) < thr) * 255).astype('uint8'))
    big = Image.new('L', (m.width + 2, m.height + 2), 0); big.paste(m, (1, 1))
    ImageDraw.floodfill(big, (0, 0), 128)
    return Image.fromarray(((np.array(big) != 128) * 255).astype('uint8')).crop((1, 1, m.width + 1, m.height + 1))


def component(mask, seed):
    m = mask.copy(); ImageDraw.floodfill(m, seed, 100)
    return Image.fromarray(((np.array(m) == 100) * 255).astype('uint8'))


sheet = Image.open(P / 'runners_sheet_codex.png').convert('RGB')
fg = background(sheet, 244)
for name, seed in dict(hop=(130, 420), stick=(410, 420), bounce=(690, 370), push=(1040, 420), sit=(1370, 440)).items():
    m = component(fg, seed); x0, y0, x1, y1 = m.getbbox()
    box = (x0 - 4, y0 - 4, x1 + 4, y1 + 4); m = m.crop(box); w, h = m.size
    out = Image.new('RGB', (w, h), 'white'); out.paste(sheet.crop(box), (0, 0), m.filter(ImageFilter.GaussianBlur(.7)))
    out.resize((w * 2, h * 2), L).save(F / f'p_{name}.png')
    s = Image.new('RGB', (w * 2, h * 2), 'white'); s.paste((12, 12, 12), (0, 0), m.resize((w * 2, h * 2), L)); s.save(F / f's_{name}.png')
    print(name, w, h, box[1], box[3])

e = Image.open(sys.argv[1]).convert('RGB').crop((520, 960, 980, 1340))
fe = background(e, 250); m = ImageChops.lighter(component(fe, (230, 200)), component(fe, (400, 60)))
m = ImageChops.lighter(m, component(fe, (350, 170)))
o = Image.new('RGB', e.size, 'white'); o.paste(e, (0, 0), m); o.crop(m.getbbox()).save(F / 'emoji3d.png')

w = Image.open(P / 'watch_codex.jpg').convert('RGB')
cx, cy = 776, 372
ImageDraw.Draw(w).text((cx, cy - 6), '180', font=ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf', 88), fill='white', anchor='mm')
big = Image.new('RGBA', (w.width * 2, w.height * 2)); b = ImageDraw.Draw(big); R, red = 330, (204, 48, 58, 255)
b.ellipse((2 * cx - R, 2 * cy - R, 2 * cx + R, 2 * cy + R), outline=red, width=44)
k = R * .68; b.line((2 * cx - k, 2 * cy - k, 2 * cx + k, 2 * cy + k), fill=red, width=44)
big = big.resize(w.size, L); w.paste(big, (0, 0), big); w.crop((236, 72, 1316, 672)).save(F / 'watch180.png')
Image.open(P / 'happy_pexels29485415.jpg').convert('RGB').save(F / 'happy.png')
