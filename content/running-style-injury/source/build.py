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
def tr(s, ko, a, b):
    return (f'<div class="tr"><div style="width:120px">{img("ic_" + s, 104, 95)}</div><div style="width:200px"><p class="tn" style="color:{D[s]}">{ko}</p></div>'
            f'<div style="width:284px"><p class="td">{a}%</p></div><div style="width:284px"><p class="td">{b}%</p></div></div>')


CARDS = [
    ('kind-cover center', [
        '<h1 class="headline">부상 잘 당하는<br><span class="accent">러닝 스타일</span><br>따로 있을까?</h1>', gap(36),
        wrap(888, 760, img('cover', 888, 760, alt='다섯 가지 러닝 스타일 실루엣'), at(354, 440, 230, img('emoji', 230, 230)))]),
    ('kind-map center', [
        '<h1 class="headline">러닝 스타일은<br><span class="accent">5가지</span>로 나눠요</h1>', gap(30),
        '<p class="ax">↑ 케이던스 높음</p>', gap(8),
        wrap(888, 750, img('style_map', 888, 750, alt='케이던스와 듀티팩터로 나눈 다섯 스타일 지도'),
             at(20, 66, 270, name('hop', '홉', '스텝을<br>짧고 빠르게')), at(597, 26, 286, name('stick', '스틱', '땅에 오래 붙어서')),
             at(301, 264, 286, '<p class="sn" style="color:%s;font-size:40px">싯 <span class="sd">중간</span></p>' % D['sit']),
             at(5, 276, 286, name('bounce', '바운스', '통통 튀듯')), at(316, 566, 250, name('push', '푸시', '스텝을 길게'))),
        gap(8), '<p class="ax">발이 땅에 붙어 있는 시간 비율 높음 →</p>']),
    ('kind-crowd center', [
        '<p class="key">일반 러너 <span class="accent">631명</span>에게</p>', gap(14),
        '<h1 class="headline t70">속도도 통제 안 하고<br>그냥 편하게 뛰라고 했더니..</h1>', gap(40),
        img('crowd', 888, 600, alt='스타일 비율대로 색칠한 러너 20명'), gap(24),
        '<p class="key">스타일이 <span class="accent">제각각!</span></p>', gap(6),
        '<p class="body">케이던스는 평균 <span class="strong">160</span> 정도였어요</p>']),
    ('kind-table center', [
        '<h1 class="headline">1년 뒤<br>많이 다친 스타일은?</h1>', gap(44),
        '<div style="display:flex;width:888px;height:104px;align-items:center;flex:none"><div style="width:320px"><p class="th">러닝 스타일</p></div>'
        '<div style="width:284px"><p class="th">안 다친 러너<br>454명</p></div><div style="width:284px"><p class="th">다친 러너<br>177명</p></div></div>',
        tr('hop', '홉', '32.8', '31.6'), tr('bounce', '바운스', '27.1', '28.8'), tr('stick', '스틱', '16.3', '15.3'),
        tr('push', '푸시', '13.0', '13.0'), tr('sit', '싯', '10.8', '11.3'), gap(40),
        '<p class="key">스타일 비율이 비슷했죠?<br><span class="accent">뚜렷한 차이가 없었어요</span></p>', gap(18), CITE]),
    ('kind-graph center', [
        '<h1 class="headline">그런데<br><span class="warn">정강이</span>는 달랐어요</h1>', gap(36),
        img('fig3a', 888, 494, alt='논문 그림 3a 정강이 부상 확률'),
        wrap(888, 52, *[at(x - 100, 6, 200, f'<p class="lab" style="color:{D[s]}">{k}</p>') for x, s, k in ((168, 'bounce', '바운스'), (373, 'push', '푸시'), (577, 'stick', '스틱'), (785, 'hop', '홉'))]),
        gap(28), '<p class="key"><span style="color:#b96f00">푸시</span>가 바운스보다<br>정강이 부상 확률이 높게 추정됐어요</p>', gap(18),
        '<p class="body">단, 정강이를 다친 사람은 <span class="strong">14명</span>뿐이에요</p>', gap(16),
        '<p class="cite">싯은 추정이 불안정해 제외 · Urbaczka et al., Gait Posture 2027</p>']),
    ('kind-graph center', [
        '<h1 class="headline"><span class="accent">무릎</span>은 어땠을까?</h1>', gap(36),
        img('fig4', 888, 607, alt='논문 그림 4 케이던스와 무릎 부상 추정 확률'),
        wrap(888, 54, at(70, 6, 300, '<p class="lab">← 케이던스 낮음</p>'), at(588, 6, 300, '<p class="lab">케이던스 높음 →</p>')),
        gap(36), '<p class="key">케이던스가 높을수록<br>무릎 부상 확률이 <span class="accent">낮게 추정</span>됐어요</p>', gap(18), CITE]),
    ('kind-both center', [
        '<h1 class="headline"><span class="accent">달리는 모습</span>과 <span class="warn">훈련량</span><br>둘 다 봐야 해요</h1>', gap(52),
        img('both', 888, 430, alt='달리는 모습과 주간 훈련량 예시'), gap(12),
        '<div style="display:flex;width:888px;flex:none"><div style="width:440px"><p class="lab">달리는 모습</p></div><div style="width:448px"><p class="lab">주간 훈련량 (예시)</p></div></div>', gap(56),
        '<p class="key">케이던스가 낮은데<br>훈련량까지 많으면?</p>', gap(16),
        '<p class="body">몸에 쌓이는 부담이 <span class="strong">클 수 있다고</span><br>연구팀은 봤어요</p>']),
    ('kind-stance center', [
        '<h1 class="headline">저는 묻지도<br>따지지도 않고</h1>', gap(36),
        wrap(760, 420, at(0, 116, 760, '<p class="huge">180</p>'), at(0, 0, 760, img('ban', 760, 420))), gap(36),
        '<h1 class="headline">케이던스 180에<br>맞추라고 <span class="warn">안 합니다</span></h1>', gap(48),
        '<div class="box"><p class="body"><span class="strong">훈련량 · 몸 상태 · 달리는 모습</span><br>먼저 봅니다</p></div>']),
    ('kind-end center', [
        '<h1 class="headline">모두에게 맞는<br>스타일은 <span class="accent">없어요</span></h1>', gap(64),
        img('team', 888, 350, alt='다섯 스타일 러너가 함께 달리는 그림'), gap(64),
        '<div class="box"><p class="body">통증이 계속된다면<br>스타일보다 <span class="strong warn">원인 평가</span>가 먼저예요</p></div>', gap(56),
        '<p class="key warn">아프지 말고 재밌게 뛰세요 ♥</p>']),
]
for i, (kind, parts) in enumerate(CARDS, 1):
    html = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>러닝 스타일과 부상 {i:02d}</title><style>{CSS}</style></head>'
            f'<body><article class="card {kind}">{FRAME}{"".join(parts)}{logo(i)}</article>{SCRIPTS}</body></html>')
    (HERE / f'{i:02d}.html').write_text(html, encoding='utf-8')
print(f'{len(CARDS)} cards')
