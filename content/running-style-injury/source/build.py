"""러닝 스타일과 부상 카드 HTML 생성: source/01.html ~ 09.html (tools/cardkit의 qa.js·layers.js 포함).
글은 h1/p, 굵기 500·650·700·750·800·850만, 사진은 overflow:hidden 크롭 안의 img.
사용: python content/running-style-injury/source/build.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[2] / 'tools/cardkit'
FONT = '../../../templates/fonts/NotoSansKR-VF.ttf'
SCRIPTS = ''.join(f'<script>{(KIT / n).read_text(encoding="utf-8")}</script>' for n in ('qa.js', 'layers.js'))

CSS = f"""
@font-face{{font-family:'Noto Sans KR';src:url('{FONT}');font-weight:100 900}}
:root{{--ink:#121416;--muted:#5e6570;--blue:#0879d8;--red:#cc414a;--tint:#f0f7fc}}
*{{box-sizing:border-box}} html,body{{margin:0;padding:0;background:#fff}}
.card{{position:relative;width:1080px;height:1350px;padding:104px 96px 98px;overflow:hidden;background:#fff;
 font-family:'Noto Sans KR',sans-serif;color:var(--ink);text-align:center;display:flex;flex-direction:column;align-items:center}}
.card-frame{{position:absolute;inset:0;pointer-events:none}}
h1,p{{margin:0;text-align:center}}
.headline{{font-size:84px;font-weight:850;line-height:1.2;letter-spacing:-.035em}}
.kind-cover .headline{{font-size:88px;line-height:1.18}}
.body{{font-size:44px;font-weight:500;line-height:1.42;letter-spacing:-.02em}}
.strong{{font-weight:750}}
.key{{font-size:56px;font-weight:800;line-height:1.3;letter-spacing:-.03em}}
.item{{font-size:48px;font-weight:800;line-height:1.3;letter-spacing:-.03em}}
.note{{font-size:36px;font-weight:500;line-height:1.4;color:var(--muted);letter-spacing:-.02em}}
.safety{{font-size:38px;font-weight:700;line-height:1.42;letter-spacing:-.02em}}
.accent{{color:var(--blue)}} .warn{{color:var(--red)}}
.photo{{position:relative;overflow:hidden;width:888px;border-radius:20px;flex:none}}
.photo img{{position:absolute;display:block}}
.bubble{{position:absolute;right:24px;top:24px;background:#fff;border-radius:24px;padding:18px 30px}}
.bubble p{{font-size:40px;font-weight:750;line-height:1.32;letter-spacing:-.03em}}
.list{{display:flex;flex-direction:column;align-items:center;gap:30px}}
.pair{{display:flex;flex-direction:column;align-items:center;gap:6px}}
.box{{background:var(--tint);border-radius:20px;padding:30px 40px;width:888px;display:flex;flex-direction:column;align-items:center;gap:12px}}
.row{{display:flex;justify-content:center;align-items:baseline;gap:48px}}
.pair2{{display:flex;gap:16px;width:888px;flex:none}}
.pair2 .ph{{position:relative;overflow:hidden;flex:1;height:620px;border-radius:20px}}
.pair2 .ph img{{position:absolute;display:block}}
.tagb{{position:absolute;left:16px;right:16px;bottom:16px;background:#fff;border-radius:18px;padding:12px 14px}}
.tagb p{{font-size:34px;font-weight:750;line-height:1.3;letter-spacing:-.03em}}
.mark{{position:absolute;left:16px;top:12px;font-size:64px;font-weight:850;line-height:1}}
.cite{{font-size:30px;font-weight:500;line-height:1.35;color:var(--muted);letter-spacing:-.01em}}
.chk{{font-size:46px;font-weight:750;line-height:1.35;letter-spacing:-.03em}}
.bars{{width:888px;display:flex;flex-direction:column;gap:24px;flex:none}}
.brow{{display:flex;flex-direction:column;align-items:flex-start;gap:8px}}
.blab{{font-size:36px;font-weight:750;line-height:1.3;letter-spacing:-.02em;text-align:left}}
.bline{{display:flex;align-items:center;gap:16px;width:888px}}
.bar{{height:46px;border-radius:8px;flex:none}}
.bar80{{height:80px}}
.bnum{{font-size:34px;font-weight:800;line-height:1;text-align:left}}
.legend{{display:flex;gap:40px;justify-content:center}}
.drake{{display:flex;flex-direction:column;gap:14px;width:888px;flex:none}}
.drow{{display:flex;width:888px;height:291px;background:var(--tint);border-radius:20px;overflow:hidden}}
.dimg{{position:relative;overflow:hidden;width:436px;height:291px;flex:none}}
.dimg img{{position:absolute;display:block}}
.dtxt{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px}}
.dmark{{font-size:64px;font-weight:850;line-height:1}}
.center{{justify-content:center;padding-bottom:104px}}
.big{{font-size:72px;font-weight:850;line-height:1.15;letter-spacing:-.03em}}
"""
FRAME = ('<svg class="card-frame" width="1080" height="1350" viewBox="0 0 1080 1350" aria-hidden="true">'
         '<rect x="35" y="35" width="1010" height="1280" rx="28" fill="none" stroke="#D0DCE5" stroke-width="2"/></svg>')


import base64, sys
sys.path.insert(0, str(KIT))
from brand import logo  # 하단 로고: 홀수 R스포츠재활센터 / 짝수 Return to Sports
FIG = HERE.parent / 'assets/fig'
CITE = '<p class="cite">Urbaczka et al., Gait Posture 2027</p>'


def gap(px): return f'<div style="height:{px}px;flex:none"></div>'
def img(name, w, h, x=0, y=0, box=None, alt=''):
    """보이는 창 box=(w,h) 안에 폭 w 그림. data URI(헤드리스 decode 멈춤 회피)."""
    u = 'data:image/png;base64,' + base64.b64encode((FIG / f'{name}.png').read_bytes()).decode()
    bw, bh = box or (w, h)
    return (f'<div style="position:relative;overflow:hidden;width:{bw}px;height:{bh}px;flex:none">'
            f'<img src="{u}" alt="{alt or name}" style="position:absolute;display:block;width:{w}px;left:{x}px;top:{y}px"></div>')
def at(x, y, w, html): return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px">{html}</div>'
def wrap(w, h, *parts): return f'<div style="position:relative;width:{w}px;height:{h}px;flex:none">{"".join(parts)}</div>'


CSS += """
.t70{font-size:68px;line-height:1.25}
.sn{font-size:46px;font-weight:850;line-height:1.2;letter-spacing:-.03em}
.sd{font-size:32px;font-weight:650;line-height:1.3;letter-spacing:-.03em}
.ax{font-size:34px;font-weight:750;line-height:1.3;letter-spacing:-.03em}
.lab{font-size:34px;font-weight:800;line-height:1.25;letter-spacing:-.02em}
.th{font-size:34px;font-weight:750;line-height:1.25;letter-spacing:-.03em;color:var(--muted)}
.td{font-size:46px;font-weight:750;line-height:1.2;letter-spacing:-.02em}
.tn{font-size:46px;font-weight:850;line-height:1.2;letter-spacing:-.03em}
.tr{display:flex;align-items:center;width:888px;height:100px;border-top:2px solid #dbe4ec}
.tr>div{flex:none}
.huge{font-size:184px;font-weight:850;line-height:1;letter-spacing:-.04em}
"""
D = dict(bounce='#2f7186', push='#b96f00', stick='#23833e', hop='#c94f77', sit='#5b6676')
def name(s, ko, desc): return f'<p class="sn" style="color:{D[s]}">{ko}</p><p class="sd">{desc}</p>'
Z = dict(hop=(195, 574), stick=(220, 572), bounce=(321, 496), push=(378, 572), sit=(258, 555))  # 누끼 원래 크기(같은 배율로 줄여야 같은 사람 키)
def man(kind, s, k):
    w, h = Z[s]; return img(f'{kind}_{s}', round(w * k), round(h * k), alt=f'{s} 러너')
def sil(s, cx, ground, k=.62, up=0):
    w, h = round(Z[s][0] * k), round(Z[s][1] * k); return at(cx - w // 2, ground - h - up, w, man('s', s, k))
def style(s, ko, desc, w=290, k=.51, up=0):
    """실사 누끼 + 이름 (신발 추천 7장처럼)."""
    mh = 296; mw, h = round(Z[s][0] * k), round(Z[s][1] * k)
    return (f'<div style="width:{w}px;flex:none">{wrap(w, mh, at((w - mw) // 2, mh - h - up, mw, man("p", s, k)))}'
            f'<p class="sn" style="color:{D[s]}">{ko}</p><p class="sd">{desc}</p></div>')
def row(*c): return f'<div style="display:flex;justify-content:center;width:888px;flex:none">{"".join(c)}</div>'
def tr(s, ko, a, b):
    w, h = Z[s]; k = 92 / 574
    return (f'<div class="tr"><div style="width:110px">{man("p", s, k)}</div><div style="width:210px"><p class="tn">{ko}</p></div>'
            f'<div style="width:284px"><p class="td">{a}%</p></div><div style="width:284px"><p class="td">{b}%</p></div></div>')

def tr2(ko, a, b, fs=46):
    return (f'<div class="tr" style="height:80px"><div style="width:320px"><p class="tn" style="font-size:{fs}px">{ko}</p></div>'
            f'<div style="width:284px"><p class="td">{a}%</p></div><div style="width:284px"><p class="td">{b}%</p></div></div>')
def grp(ko): return f'<p class="key accent" style="font-size:38px">{ko}</p>'


CARDS = [
    ('kind-cover center', [
        '<h1 class="headline">부상 잘 당하는<br><span class="accent">러닝 스타일</span><br>따로 있을까?</h1>', gap(40),
        wrap(888, 740, sil('hop', 140, 356), sil('bounce', 435, 356, up=30), sil('stick', 745, 356), sil('push', 165, 740), sil('sit', 750, 740),
             at(325, 440, 250, img('emoji3d', 250, 205)))]),
    ('kind-map center', [
        '<h1 class="headline">러닝 스타일은<br><span class="accent">5가지</span>로 나눠요</h1>', gap(18),
        '<p class="ax">케이던스 + 발이 땅에 붙어 있는 시간 비율로</p>', gap(20),
        row(style('hop', '홉', '짧고 빠른 스텝'), style('bounce', '바운스', '통통 튀듯', up=24), style('stick', '스틱', '땅에 오래 붙어서')), gap(26),
        row(style('push', '푸시', '긴 스텝', 380), style('sit', '싯', '중간', 380))]),
    ('kind-crowd center', [
        '<p class="key">일반 러너 <span class="accent">631명</span>에게</p>', gap(14),
        '<h1 class="headline t70">속도도 통제 안 하고<br>그냥 편하게 뛰라고 했더니..</h1>', gap(44),
        img('crowd_still', 888, 500, alt='옆으로 달려가는 일반 러너들'), gap(44),
        '<h1 class="headline">스타일이 <span class="accent">제각각!</span></h1>', gap(18),
        '<p class="body">케이던스는 평균 <span class="strong">160</span> 정도였어요</p>']),
    ('kind-table center', [
        '<h1 class="headline">1년 뒤<br>많이 다친 스타일은?</h1>', gap(40),
        '<div style="display:flex;width:888px;height:104px;align-items:center;flex:none"><div style="width:320px"><p class="th">러닝 스타일</p></div>'
        '<div style="width:284px"><p class="th">안 다친 러너<br>454명</p></div><div style="width:284px"><p class="th">다친 러너<br>177명</p></div></div>',
        tr('hop', '홉', '32.8', '31.6'), tr('bounce', '바운스', '27.1', '28.8'), tr('stick', '스틱', '16.3', '15.3'),
        tr('push', '푸시', '13.0', '13.0'), tr('sit', '싯', '10.8', '11.3'), gap(40),
        '<p class="key">러닝 스타일로는<br><span class="accent">뚜렷한 차이가 없었어요</span></p>', gap(18), CITE]),
    ('kind-table center', [
        '<h1 class="headline"><span class="accent">듀티팩터</span>도<br><span class="accent">착지 패턴</span>도 비슷했어요</h1>', gap(28),
        '<div style="display:flex;width:888px;height:96px;align-items:center;flex:none"><div style="width:320px"><p class="th"> </p></div>'
        '<div style="width:284px"><p class="th">안 다친 러너<br>454명</p></div><div style="width:284px"><p class="th">다친 러너<br>177명</p></div></div>',
        grp('듀티팩터 (발이 땅에 붙어 있는 시간 비율)'), gap(6),
        tr2('낮음', '45.4', '46.9'), tr2('중간', '34.8', '32.2'), tr2('높음', '19.8', '20.9'), gap(24),
        grp('착지 패턴 (Footstrike pattern)'), gap(6),
        tr2('Rearfoot (뒤꿈치)', '79.5', '80.2', 34), tr2('Midfoot (중간발)', '15.9', '15.8', 34), tr2('Forefoot (앞발)', '4.6', '4.0', 34), gap(28),
        '<p class="key">전체 부상과 <span class="accent">뚜렷한 관련이 없었어요</span></p>', gap(14), CITE]),
    ('kind-graph center', [
        '<h1 class="headline">그런데 <span class="accent">케이던스</span>는?</h1>', gap(36),
        img('fig4', 888, 607, alt='논문 그림 4 케이던스와 무릎 부상 추정 확률'),
        wrap(888, 54, at(70, 6, 300, '<p class="lab">← 케이던스 낮음</p>'), at(588, 6, 300, '<p class="lab">케이던스 높음 →</p>')),
        gap(36), '<p class="key">분당 9.7스텝 높은 러너는<br><span class="accent">무릎 부상 오즈가 27% 낮았어요</span></p>', gap(18),
        '<p class="cite">속도는 보정하지 않음 · Urbaczka et al., Gait Posture 2027</p>']),
    ('kind-stance center', [
        '<h1 class="headline">그럼 <span class="accent">몇으로</span><br>뛰어야 할까?</h1>', gap(30),
        img('watch180', 888, 493, alt='케이던스 180 금지', box=(888, 316), y=-88), gap(26),
        '<p class="body">속도마다 적당한 케이던스는 <span class="strong">아직 몰라요</span></p>', gap(20),
        '<p class="key">그래서 저는 묻지도 따지지도 않고</p>', gap(8),
        '<h1 class="headline">케이던스 180에<br>맞추라고 <span class="warn">안 합니다</span></h1>', gap(22),
        '<p class="body">다만 무릎 부상이 있다면 케이던스 조정은<br><span class="strong accent">상황에 따라 사용해볼 수 있어요</span></p>']),
    ('kind-both center', [
        '<h1 class="headline"><span class="warn">무릎이 아픈</span><br>러너라면?</h1>', gap(44),
        img('legs_still', 888, 490, alt='달리는 다리 옆모습'), gap(44),
        '<p class="key">케이던스를 조심스럽게<br>살펴볼 <span class="accent">힌트</span>는 돼요</p>', gap(18),
        '<p class="body">올리면 낫는다는 뜻은 아니에요</p>']),
    ('kind-end center', [
        '<h1 class="headline">모두에게 맞는<br>스타일은 <span class="accent">없어요</span></h1>', gap(44),
        img('happy', 888, 592, box=(888, 500), y=-70, alt='손잡고 웃으며 달리는 러너들'), gap(44),
        '<div class="box"><p class="body">통증이 계속된다면<br>스타일보다 <span class="strong warn">원인 평가</span>가 먼저예요</p></div>', gap(40),
        '<p class="key warn">아프지 말고 재밌게 뛰세요 ♥</p>']),
]
for i, (kind, parts) in enumerate(CARDS, 1):
    html = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>러닝 스타일과 부상 {i:02d}</title><style>{CSS}</style></head>'
            f'<body><article class="card {kind}">{FRAME}{"".join(parts)}{logo(i)}</article>{SCRIPTS}</body></html>')
    (HERE / f'{i:02d}.html').write_text(html, encoding='utf-8')
print(f'{len(CARDS)} cards')
