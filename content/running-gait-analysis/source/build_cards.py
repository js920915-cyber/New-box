CSS += """
.boxes{display:flex;flex-direction:column;gap:22px;width:888px;flex:none}
.boxes .box{padding:34px 40px}
.panels{display:flex;gap:16px;width:888px;flex:none}
.panel{flex:1;background:var(--tint);border-radius:20px;padding:28px 14px 26px;display:flex;flex-direction:column;align-items:center}
.ptitle{font-size:34px;font-weight:800;line-height:1.3;letter-spacing:-.03em}
.psub{font-size:28px;font-weight:650;line-height:1.3;color:var(--muted);letter-spacing:-.02em}
.vbars{display:flex;align-items:flex-end;justify-content:center;gap:14px;height:262px;flex:none}
.vcol{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;width:120px;gap:8px}
.vbar{width:76px;border-radius:10px 10px 0 0;flex:none}
.vnum{font-size:36px;font-weight:850;line-height:1;letter-spacing:-.02em}
.vlab{height:70px;font-size:28px;font-weight:650;line-height:1.25;color:var(--muted);letter-spacing:-.03em}
.base{width:400px;border-top:2px solid #b8c4ce;flex:none}
.pres{font-size:32px;font-weight:750;line-height:1.34;letter-spacing:-.03em}
.flow{display:flex;align-items:center;justify-content:center;gap:10px;width:888px;flex:none}
.fcell{background:var(--tint);border-radius:16px;padding:18px 16px;display:flex;align-items:center;justify-content:center}
.fcell p{font-size:32px;font-weight:750;line-height:1.3;letter-spacing:-.03em}
.farrow{font-size:32px;font-weight:700;color:var(--muted);line-height:1}
.steps2{display:flex;flex-direction:column;gap:26px;width:888px;flex:none}
.srow{display:flex;align-items:center;gap:24px;text-align:left}
.snum{width:76px;height:76px;border-radius:38px;background:var(--blue);display:flex;align-items:center;justify-content:center;flex:none}
.snum p{font-size:40px;font-weight:850;color:#fff;line-height:1}
.stxt{display:flex;flex-direction:column;gap:4px;align-items:flex-start}
.stxt p{text-align:left}
"""

BLUE, GRAY = '#0879d8', '#9aa3ad'
PAIN_PX = 29  # 통증 1점당 막대 높이(px), 4.5점 → 131px


def vcol(label, v, color, fmt='{:.1f}'):
    h = round(v * PAIN_PX)
    return (f'<div class="vcol"><p class="vnum" style="color:{color}">{fmt.format(v)}</p>'
            f'<div class="vbar" style="height:{h}px;background:{color}"></div>'
            f'<p class="vlab">{label}</p></div>')


def vcol_pending(label):
    return (f'<div class="vcol"><p class="vnum" style="color:{GRAY}">?</p>'
            f'<div class="vbar" style="height:100px;background:#d5dbe1"></div>'
            f'<p class="vlab">{label}</p></div>')


# Esculier 2018 표 2 VAS-R T20(20주째) 평균, ITT
ESC = {'edu': 2.4, 'ex': 3.0, 'gait': 2.5}


def panel_esculier():
    if ESC is None:
        bars = vcol_pending('교육만') + vcol_pending('+운동') + vcol_pending('+자세<br>교정')
        res = '<p class="pres warn">원문 표 확인 중</p>'
    else:
        bars = (vcol('교육만', ESC['edu'], GRAY) + vcol('+운동', ESC['ex'], GRAY)
                + vcol('+자세<br>교정', ESC['gait'], BLUE))
        res = '<p class="pres">셋 다 좋아졌고<br><span class="accent">차이는 뚜렷하지 않았어요</span></p>'
    return ('<div class="panel"><p class="ptitle">훈련 조절 교육에<br>자세 교정을 더하면?</p>'
            f'<p class="psub">{ESC_SUB}</p>' + gap(18)
            + f'<div class="vbars">{bars}</div><div class="base"></div>' + gap(8)
            + gap(14) + res + '</div>')


ESC_SUB = '달릴 때 통증 · 20주째<br>(10점 만점 · 시작 5.3~6.5점)'


def panel_desouza():
    bars = vcol('안 함', 4.5, GRAY) + vcol('부드럽게<br>착지', 1.2, BLUE) + vcol('걸음 수<br>늘리기', 1.5, BLUE)
    return ('<div class="panel"><p class="ptitle">아무것도 안 할 때와<br>비교하면?</p>'
            '<p class="psub">달릴 때 통증 · 6개월 뒤<br>(10점 만점 · 시작 5.4~6.1점)</p>' + gap(18)
            + f'<div class="vbars">{bars}</div><div class="base"></div>' + gap(8)
            + gap(14)
            + '<p class="pres">자세 교정 쪽이<br><span class="accent">통증이 더 낮았어요</span></p></div>')


def step(n, head, sub):
    return (f'<div class="pair"><p class="item"><span class="accent">{n}</span> {head}</p>'
            f'<p class="note">{sub}</p></div>')


CARDS = [
    # 1 표지
    ('kind-cover center', [
        '<h1 class="headline">제 러닝 자세,<br><span class="accent">뭐가 잘못됐나요?</span></h1>', gap(44),
        slot(600, '사진 자리 — 트레드밀에서 달리는 모습 촬영 장면'), gap(40),
        '<p class="body">자세 바꾸려고 분석 받으러 오신 분께<br>제가 드리는 <span class="strong">솔직한 답</span></p>']),
    # 2 답 먼저 (대표 상담 말투)
    ('kind-honest center', [
        '<h1 class="headline">솔직히,<br>잘못된 걸 <span class="accent">못 찾을 때가</span><br><span class="accent">많아요</span></h1>', gap(100),
        '<div class="box" style="padding:40px 40px;gap:14px">'
        '<p class="key">원하시면 찾아 드릴 수는 있어요</p>'
        '<p class="body">영상에서 보이는 특징은<br>하나하나 짚어 드릴게요</p></div>', gap(96),
        '<p class="key">그런데…</p>']),
    # 3 그런데
    ('kind-doubt center', [
        '<h1 class="headline">그런데 찾은 그게<br><span class="accent">문제일까요?</span></h1>', gap(56),
        '<div class="boxes">'
        '<div class="box"><p class="item">지금 아픈 이유라고<br>말하기 어려울 수 있어요</p></div>'
        '<div class="box"><p class="item">고친다고 나을지<br>알 수 없어요</p></div>'
        '<div class="box"><p class="item">다른 곳이<br>새로 아플 수도 있어요</p></div>'
        '</div>', gap(52),
        '<p class="body">물론 자세를 바꿔서<br><span class="strong">좋아지는 분도 있어요</span></p>']),
    # 4 연구 그래프
    ('kind-chart center', [
        '<h1 class="headline">자세 교정을<br><span class="accent">더했더니?</span></h1>', gap(8),
        '<p class="note">무릎 앞쪽이 아픈 러너, 두 연구</p>', gap(32),
        '<div class="panels">' + panel_esculier() + panel_desouza() + '</div>', gap(32),
        '<p class="body">도움이 될 수는 있지만<br><span class="strong">그것만이 답은 아니에요</span></p>', gap(16),
        '<p class="cite">Esculier et al. 2018 · de Souza Júnior et al. 2024</p>']),
    # 5 왜
    ('kind-why center', [
        '<h1 class="headline">지금 자세는<br>내 몸이 찾은<br><span class="accent">방식</span>일 수 있어요</h1>', gap(56),
        '<p class="body">다리 길이, 힘줄, 근력…<br>각자 가진 조건에 맞춰<br>익숙해진 달리기예요</p>', gap(56),
        '<div class="box" style="padding:38px 40px">'
        '<p class="body">다만 몸이 <span class="strong">부상 위험까지</span><br>알아서 줄여 주진 않는다는<br>시각도 있어요</p></div>', gap(24),
        '<p class="cite">Vikash Sharma (PT) · Physio Insights Podcast EP32</p>']),
    # 6 그래서
    ('kind-when center', [
        '<h1 class="headline">같은 곳이 또 아프다면,<br>자세도 <span class="accent">더 자세히</span> 봐요</h1>', gap(56),
        '<div class="list" style="gap:34px">'
        + step('①', '최근 얼마나 뛰었나', '거리·속도를 갑자기 늘리진 않았는지')
        + step('②', '그 부위가 버틸 힘(capacity)', '근력과 움직임 평가')
        + step('③', '그 부위에 부하가 큰 자세인가', '러닝 분석')
        + '</div>', gap(56),
        '<div class="box" style="padding:34px 40px;gap:10px">'
        '<p class="key">바꿀 이유가 있으면<br><span class="accent">조금씩</span>, 반응을 보며</p>'
        '<p class="note">원래 아프던 곳과 새로 불편한 곳을 함께 봐요</p></div>']),
    # 7 센터
    ('kind-end center', [
        '<h1 class="headline">그래도 러닝 분석은<br><span class="accent">꼭 해요</span></h1>', gap(36),
        '<p class="body">어떻게 달리는지 봐야<br>부담이 커질 만한 움직임을 살필 수 있어요</p>', gap(48),
        '<div class="flow">'
        '<div class="fcell"><p>인터뷰</p></div><p class="farrow">→</p>'
        '<div class="fcell"><p>신체 평가</p></div><p class="farrow">→</p>'
        '<div class="fcell"><p>러닝 분석</p></div><p class="farrow">→</p>'
        '<div class="fcell"><p>필요할 때만<br>교정</p></div></div>', gap(52),
        '<p class="key">“지금 자세 그대로 뛰셔도 돼요”도<br><span class="accent">분석 결과</span>예요</p>', gap(16),
        '<p class="body">무엇이 보였고, 왜 그대로 두는지<br>설명해 드려요</p>', gap(48),
        '<p class="note">같은 곳이 자꾸 아픈 러너에게 보내 주세요</p>']),
]
