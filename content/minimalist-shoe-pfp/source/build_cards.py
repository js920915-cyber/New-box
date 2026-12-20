BLUE = '#0879d8'
FIG = '../assets/fig'
CITE_B = 'Bonacci et al., J Sci Med Sport 2018'

# 그림 1A 원본 크롭(950×495 → 888×463), 아래에 조건 이름(원본 x 230·445·660·860 → ×0.9347)
def fig1a():
    labs = [(215, '쿠션화'), (416, '쿠션화<br>+발걸음↑'), (617, '미니멀'), (804, '미니멀<br>+발걸음↑')]
    lab_html = ''.join(
        f'<div style="position:absolute;left:{x - 110}px;top:0;width:220px"><p class="lab">{t}</p></div>' for x, t in labs)
    return (f'<div class="photo" style="height:463px;border-radius:0"><img src="{FIG}/fig1a.jpg" alt="Bonacci 2018 그림 1A" '
            f'style="width:888px;left:0;top:0"></div>'
            f'<div style="position:relative;width:888px;height:92px;flex:none">{lab_html}</div>')


def person(kind, name, val, color):
    return (f'<div class="pcol"><div class="pimg"><img src="{FIG}/person_{kind}.svg" alt="{name}" '
            f'style="width:130px;left:30px;top:0"></div><p class="plab">{name}</p>'
            f'<p class="pval" style="color:{color}">{val}</p></div>')


import base64 as _b64, pathlib as _pl
_SHOE_DIR = _here.parent / 'assets' / 'shoes'
def _uri(file):
    return 'data:image/jpeg;base64,' + _b64.b64encode((_SHOE_DIR / f'{file}_card.jpg').read_bytes()).decode()
def shoe(file, name, spec):
    return (f'<div class="scol"><div class="simg"><img src="{_uri(file)}" alt="{name}" '
            f'style="width:360px;left:36px;top:0"></div><p class="sname">{name}</p>'
            f'<p class="sspec">{spec}</p></div>')


CSS += """
.lab{font-size:30px;font-weight:700;line-height:1.25;letter-spacing:-.02em}
.prow{display:flex;justify-content:space-between;width:888px;flex:none}
.pcol{display:flex;flex-direction:column;align-items:center;gap:10px;width:212px}
.pimg{position:relative;overflow:hidden;width:190px;height:260px}
.pimg img{position:absolute;display:block}
.plab{font-size:32px;font-weight:700;line-height:1.25;letter-spacing:-.03em}
.pval{font-size:60px;font-weight:850;line-height:1.1;letter-spacing:-.03em}
.step{font-size:44px;font-weight:750;line-height:1.35;letter-spacing:-.03em}
.arrow{font-size:44px;font-weight:800;line-height:1;color:var(--blue)}
.left{text-align:left}
.sgrid{display:flex;flex-wrap:wrap;justify-content:space-between;row-gap:16px;width:888px;flex:none}
.scol{display:flex;flex-direction:column;align-items:center;gap:4px;width:432px}
.simg{position:relative;overflow:hidden;width:432px;height:210px;border-radius:16px}
.simg img{position:absolute;display:block}
.sname{font-size:30px;font-weight:750;line-height:1.25;letter-spacing:-.03em}
.sspec{font-size:30px;font-weight:700;line-height:1.25;letter-spacing:-.02em;color:var(--blue)}
"""
RED = '#cc414a'

CARDS = [
    # 01 표지
    ('kind-cover center', [
        '<h1 class="headline">러너의 무릎 통증<br><span class="accent">신발 추천</span> 들어갑니다</h1>', gap(48),
        slot(760, '사진 자리 · 서 있는 사람 + 맥시멀 쿠셔닝화 크게 겹치기')]),
    # 02 한 장 요약
    ('kind-summary center', [
        '<p class="note">먼저 결론</p>', gap(20),
        '<h1 class="headline">쿠션을 더하기보다<br><span class="accent">신발을 낮춰 보는 것</span>도<br>방법이에요</h1>', gap(56),
        '<div class="box" style="gap:18px">'
        '<p class="body">쿠션화 vs 미니멀 신발 연구에서<br>미니멀 쪽 <span class="strong">무릎뼈 뒤 압력</span>(추정치)이 낮았어요</p>'
        '<p class="body">발걸음 수까지 늘리면<br><span class="strong">가장 많이</span> 줄었어요</p></div>', gap(28),
        '<p class="safety">단, 통증 변화는 재지 않았어요<br>바꿀 땐 <span class="warn">천천히</span></p>']),
    # 03 왜 아플까
    ('kind-why center', [
        '<h1 class="headline">달릴 때 무릎뼈는<br><span class="accent">얼마나 눌릴까?</span></h1>', gap(48),
        '<p class="body">달릴 때 허벅지 앞 근육이<br>무릎뼈를 넓적다리뼈 쪽으로 눌러요</p>', gap(40),
        '<p class="note">한 걸음마다 무릎뼈 뒤를 누르는 최대 힘</p>', gap(8),
        '<p class="big accent">체중의 약 4배</p>', gap(40),
        '<div class="box"><p class="body">이 힘이 <span class="strong">걸음마다 반복</span>돼요<br>많이 달릴수록 쌓이는 양도 커져요</p></div>', gap(24),
        '<p class="cite">Esculier et al., J Athl Train 2020</p>']),
    # 04 그래프 A — 원본 그림
    ('kind-graph center', [
        '<h1 class="headline">신발을 바꿔 봤더니?</h1>', gap(16),
        '<p class="note">무릎 앞 통증 러너 15명 · 무릎뼈 뒤 압력(계산한 추정치)</p>', gap(28),
        fig1a(), gap(8),
        '<p class="note">큰 기호 = 평균 · 작은 점 = 참가자 한 명</p>', gap(28),
        '<p class="key">쿠션화보다 미니멀 + 발걸음↑에서<br>평균 <span class="accent">27%</span> 낮았어요</p>', gap(20),
        f'<p class="cite">{CITE_B}, 그림 1A</p>']),
    # 05 그래프 B — 사람 4명
    ('kind-graph center', [
        '<h1 class="headline">신발을 바꿔 봤더니?</h1>', gap(16),
        '<p class="note">같은 15명이 네 조건을 모두 달렸어요</p>', gap(40),
        '<div class="prow">'
        + person('thick', '쿠션화', '기준', '#5e6570')
        + person('thick', '쿠션화<br>+발걸음↑', '−16%', BLUE)
        + person('thin', '미니멀', '−15%', BLUE)
        + person('thin', '미니멀<br>+발걸음↑', '−27%', BLUE)
        + '</div>', gap(44),
        '<div class="box"><p class="body">신발만 바꿔도, 발걸음만 늘려도 줄었고<br><span class="strong">둘을 같이 하면 가장 많이</span> 줄었어요</p></div>', gap(24),
        '<p class="note">기준: 쿠션화 + 평소 걸음 수 · 최대 압력 추정치<br>발걸음↑ = 각 신발의 평소 1분 걸음 수 +10%</p>', gap(16),
        f'<p class="cite">{CITE_B}</p>']),
    # 06 왜 줄었을까
    ('kind-why center', [
        '<h1 class="headline">왜 줄었을까?</h1>', gap(56),
        '<p class="step">미니멀 신발 · 발걸음↑에서</p>', gap(16), '<p class="arrow">↓</p>', gap(16),
        '<p class="step">무릎이 <span class="accent">덜 굽혀졌어요</span></p>', gap(12),
        '<p class="note">무릎 굽힘 평균 41° → 38°(미니멀) → 36°(둘 다)</p>', gap(48),
        '<div class="box"><p class="body">연구진은 무릎이 덜 굽혀진 것을<br>압력이 줄어든 <span class="strong">주된 이유</span>로 봤어요</p></div>', gap(28),
        '<p class="cite">Bonacci et al., J Sci Med Sport 2018</p>']),
    # 07 다른 연구도
    ('kind-review center', [
        '<h1 class="headline">다른 연구들도<br><span class="accent">그럴까?</span></h1>', gap(28),
        '<p class="note">신발·깔창 연구 33편 분석 · 미니멀 vs 일반 달리기 비교 6편</p>', gap(36),
        '<div class="box" style="gap:10px"><p class="item accent">미니멀 신발 vs 일반 러닝화</p>'
        '<p class="body">달릴 때 무릎뼈 뒤 부담 ↓<br>다만 줄어든 폭은 <span class="strong">작은 편</span>이에요</p></div>', gap(24),
        '<div class="box" style="gap:10px"><p class="item">아치 받쳐 주는 깔창</p>'
        '<p class="body">깔창 없을 때와 뚜렷한 차이 없음</p></div>', gap(28),
        '<p class="note">근거 확실성은 아직 낮아요 · 무릎 통증 러너 연구는 1편</p>', gap(16),
        '<p class="cite">Kayll et al., Br J Sports Med 2023</p>']),
    # 08 꼭 발가락 신발?
    ('kind-shoes center', [
        '<h1 class="headline">꼭 <span class="accent">발가락 신발</span>일<br>필요는 없어요</h1>', gap(16),
        '<p class="body">가볍고 · 얇고 · 잘 휘는 낮은 신발</p>', gap(20),
        '<div class="sgrid">'
        + shoe('fivefingers_vrunretro', '비브람 파이브핑거스', '밑창 고무 4mm')
        + shoe('merrell_vg6boa', '머렐 베이퍼 글러브 6 BOA', '6mm · 드롭 0')
        + shoe('topo_st6', '토포 ST-6', '14mm · 드롭 0')
        + shoe('altra_racer2', '알트라 에스칼란테 레이서 2', '22mm · 드롭 0')
        + '</div>', gap(24),
        '<p class="note">밑창 높이 · 연구 속 일반 쿠션화는 31mm</p>', gap(10),
        '<p class="cite">사양·사진: 각 제조사 · 파이브핑거스 사진은 판매처</p>']),
    # 09 바꾸기 전에
    ('kind-check center', [
        '<h1 class="headline">바꾸기 전에<br><span class="accent">꼭 확인</span>하세요</h1>', gap(44),
        '<div class="box" style="gap:10px"><p class="item">짧은 구간부터 천천히</p>'
        '<p class="body">발·종아리·아킬레스힘줄이 적응할 시간<br>다음 날 반응 보기 · 새 통증이나<br>기존 통증이 심해지면 멈추기</p></div>', gap(20),
        '<div class="box" style="gap:10px"><p class="item">달리다 최근 무릎 앞이 아파졌다면</p>'
        '<p class="body">신발보다 <span class="strong">달리는 양 조절</span>이 먼저</p></div>', gap(20),
        '<div class="box" style="gap:10px"><p class="item">오래가거나 자꾸 재발한다면</p>'
        '<p class="body">신발·발걸음 바꾸기를 고려해요</p></div>', gap(24),
        '<p class="cite">Esculier et al., J Athl Train 2020</p>']),
    # 10 센터
    ('kind-end center', [
        '<h1 class="headline">모두에게 맞는<br>신발은 <span class="accent">없어요</span></h1>', gap(28),
        '<p class="body">기본은 달리는 양 조절과 근력 운동<br>신발은 <span class="strong">더해 볼 수 있는 선택지</span>예요</p>', gap(40),
        '<div class="box"><p class="safety">통증이 계속된다면<br>신발보다 <span class="warn">원인 평가</span>가 먼저예요</p></div>', gap(24),
        '<p class="note">무릎 아픈 러닝 친구에게 보내 주세요</p>']),
]
