"""그림 만들기: 스타일 그래픽(SVG→PNG) + 논문 원본 그림 3a·4 자르기(CC BY 4.0). 사용: python source/make_figs.py <논문 PDF>"""
import subprocess, sys, tempfile, shutil
from pathlib import Path
from runner import place
H = Path(__file__).resolve().parent; OUT = H.parent / 'assets/fig'
C = dict(bounce='#4f8fa3', push='#f59e1b', stick='#3aa655', hop='#e8799a', sit='#7c8798')
T = dict(bounce='#e3eff3', push='#fdf0d9', stick='#e2f3e6', hop='#fce8ee', sit='#eceff2')
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'


def save(name, w, h, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'
    (OUT / f'{name}.svg').write_text(svg, encoding='utf-8')
    d = Path(tempfile.mkdtemp()); (d / 'a.html').write_text(f'<body style="margin:0">{svg}', encoding='utf-8')
    subprocess.run([CHROME, '--headless', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2',
                    '--default-background-color=00000000', f'--user-data-dir={d/"p"}', f'--window-size={w},{h}',
                    f'--screenshot={OUT / (name + ".png")}', (d / 'a.html').as_uri()], capture_output=True, timeout=50)
    shutil.rmtree(d, ignore_errors=True)


def line(x1, x2, y, c, w=4): return f'<path d="M{x1} {y}H{x2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
def tile(x, y, w, h, c): return f'<rect x="{x+5}" y="{y+5}" width="{w-10}" height="{h-10}" rx="22" fill="{c}"/>'
def darr(x1, y1, x2, y2, c):
    """양쪽 화살표"""
    from math import atan2, cos, sin
    a = atan2(y2 - y1, x2 - x1); o = f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}" stroke-width="6" stroke-linecap="round"/>'
    for (x, y, s) in ((x2, y2, 1), (x1, y1, -1)):
        for d in (2.6, -2.6):
            o += f'<path d="M{x} {y}L{x+s*18*cos(a+d):.1f} {y+s*18*sin(a+d):.1f}" stroke="{c}" stroke-width="6" stroke-linecap="round"/>'
    return o


def style_map():
    w, h = 296, 250; b = ''
    b += tile(0, 0, 2 * w, h, T['hop']) + tile(2 * w, 0, w, 2 * h, T['stick']) + tile(w, h, w, h, T['sit'])
    b += tile(0, h, w, 2 * h, T['bounce']) + tile(w, 2 * h, 2 * w, h, T['push'])
    # 홉: 짧고 빠른 스텝 = 촘촘한 발자국
    b += line(300, 566, 218, C['hop']) + place('hop', 440, 214, .47, C['hop'])
    b += ''.join(f'<path d="M{310+i*50} 236q25 -14 50 0" fill="none" stroke="{C["hop"]}" stroke-width="5" stroke-linecap="round"/>' for i in range(5))
    # 스틱: 땅에 오래 붙음 = 굵은 바닥선
    b += place('stick', 748, 452, .66, C['stick']) + line(632, 852, 459, C['stick'], 14)
    # 싯
    b += line(350, 540, 472, C['sit']) + place('sit', 452, 469, .36, C['sit'])
    # 바운스: 바닥에서 뜬 높이
    b += line(40, 256, 712, C['bounce']) + place('bounce', 150, 694, .66, C['bounce']) + darr(222, 648, 222, 698, C['bounce'])
    # 푸시: 긴 스텝
    b += line(560, 868, 700, C['push']) + place('push', 726, 697, .47, C['push']) + darr(590, 724, 838, 724, C['push'])
    save('style_map', 888, 750, b)


def cover():
    k = '#111417'; P = [('bounce', 160, 385), ('push', 455, 385), ('stick', 750, 385), ('hop', 210, 745), ('sit', 730, 745)]
    save('cover', 888, 760, ''.join(place(s, x, g, .84, C[s], k) for s, x, g in P))


def crowd():
    # 표 1 전체 비율 근사: 홉 6·바운스 6·스틱 3·푸시 3·싯 2 (20명)
    seq = 'hop bounce hop stick push hop sit bounce hop push bounce hop stick bounce hop push bounce stick bounce sit'.split()
    b = ''.join(place(s, 90 + (i % 5) * 178, 142 + (i // 5) * 148, .34, C[s]) for i, s in enumerate(seq))
    save('crowd', 888, 600, b)


def team():
    b = line(20, 868, 330, '#c8d2da', 5) + ''.join(place(s, x, 327, .7, C[s]) for x, s in ((84, 'hop'), (240, 'sit'), (442, 'bounce'), (612, 'stick'), (776, 'push')))
    save('team', 888, 350, b)


def both():
    b = tile(0, 0, 440, 430, '#f0f7fc') + tile(448, 0, 440, 430, '#f0f7fc')
    b += line(60, 380, 398, '#9fb4c4', 5) + place('push', 220, 395, .84, '#0879d8')
    for i, v in enumerate((90, 125, 170, 235, 330)):
        b += f'<rect x="{500+i*70}" y="{398-v}" width="50" height="{v}" rx="8" fill="{"#cc414a" if i == 4 else "#8fb9dc"}"/>'
    b += line(490, 846, 400, '#9fb4c4', 5)
    save('both', 888, 430, b)


def heads():
    for s in C: save('ic_' + s, 120, 110, place(s, 58, 104, .25, C[s]))
    save('ban', 760, 420, '<circle cx="380" cy="210" r="190" fill="none" stroke="#cc414a" stroke-width="30"/><path d="M248 76L512 344" stroke="#cc414a" stroke-width="30"/>')
    save('emoji', 220, 220, '<text x="110" y="172" font-size="170" text-anchor="middle" font-family="Segoe UI Emoji">🤔</text>')


def paper(pdf):
    import fitz
    d = fitz.open(pdf); p = d[5]
    p.draw_rect(fitz.Rect(157, 148.3, 306, 240.5), color=(.8, .25, .29), width=1.6)
    p.get_pixmap(clip=fitz.Rect(127, 54, 464, 241.5), dpi=420).save(OUT / 'fig3a.png')
    d[6].get_pixmap(clip=fitz.Rect(130, 55, 463, 282.5), dpi=420).save(OUT / 'fig4.png')


if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex: [f.result() for f in [ex.submit(g) for g in (style_map, cover, crowd, team, both, heads)]]
    paper(sys.argv[1])
