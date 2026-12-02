CSS += """
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;width:888px;flex:none}
.grid2{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;width:888px;flex:none}
.cell{background:var(--tint);border-radius:18px;padding:22px 12px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px}
.mini{position:relative;height:130px;border-radius:16px;background:#eef1f4;display:flex;align-items:center;justify-content:center}
.mini p{font-size:30px;font-weight:650;line-height:1.3;color:var(--muted);letter-spacing:-.02em}
.step{font-size:40px;font-weight:650;line-height:1.42;letter-spacing:-.02em}
.scale{position:relative;width:888px;height:96px;display:flex;flex:none;border-radius:14px;overflow:hidden}
.seg{height:96px;display:flex;align-items:center;justify-content:center}
.seg p{font-size:32px;font-weight:750;line-height:1.2;letter-spacing:-.02em}
.ticks{position:relative;width:888px;height:44px;flex:none}
.ticks p{position:absolute;top:6px;width:80px;margin-left:-40px;font-size:30px;font-weight:650;line-height:1.2;color:var(--muted)}
.pin{position:relative;width:888px;height:96px;flex:none}
.pin p{position:absolute;top:0;width:200px;margin-left:-100px;font-size:36px;font-weight:850;line-height:1.3;color:var(--blue)}
.study{width:888px;display:flex;flex-direction:column;align-items:center;gap:6px;flex:none}
.bars .bline{width:740px}
.bars .bar{height:36px}
.sline{width:888px;border-top:2px solid #D0DCE5;flex:none}
"""

BLUE, GRAY, RED = '#0879d8', '#9aa3ad', '#cc414a'
X = lambda v: round((v + 12) / 24 * 888)  # FPI 점수 → 눈금 x(px)


def bar(label, v, mx, w, color):
    px = round(v / mx * w)
    return (f'<div class="bline"><p class="blab" style="width:150px">{label}</p>'
            f'<div class="bar" style="width:{px}px;background:{color}"></div>'
            f'<p class="bnum" style="color:{color}">{v:.2f}</p></div>')


def seg(a, b, color, label, ink='#fff'):
    return (f'<div class="seg" style="width:{X(b) - X(a)}px;background:{color}">'
            f'<p style="color:{ink}">{label}</p></div>')


def tick(v, txt):
    return f'<p style="left:{X(v)}px">{txt}</p>'


CARDS = [
    # 1 표지
    ('kind-cover center', [
        '<h1 class="headline">회내가 있으면<br>달릴 때 <span class="accent">나쁜 걸까?</span></h1>', gap(44),
        slot(600, '사진 자리 — 러너 발을 뒤에서 본 모습'), gap(40),
        '<p class="body">발이 안쪽으로 구르는 움직임 \'회내\'<br>연구로 다시 봤어요</p>']),
    # 2 정의·역사
    ('kind-history center', [
        '<h1 class="headline">회내, 언제부터<br><span class="accent">\'나쁜 발\'</span>이 됐을까?</h1>', gap(34),
        '<div class="box"><p class="item">회내(pronation)란?</p>'
        '<p class="body">발을 디딜 때 발이 안쪽으로 구르는 듯한<br><span class="strong">3차원 움직임</span>이에요</p></div>', gap(34),
        '<p class="body">100여 년 전 일부 연구자들은<br>발 통증 사례를 관찰하고, 평발을<br>유인원 발에 빗대어 \'문제 있는 발\'로 봤어요</p>', gap(28),
        '<p class="key">주로 관찰에 의존한 생각이었고<br>실험으로 검증되진 않았어요</p>', gap(24),
        '<p class="cite">Behling et al., Biol Rev 2023</p>']),
    # 3 FPI 재는 법
    ('kind-measure center', [
        '<h1 class="headline">서 있는 회내,<br><span class="accent">어떻게 잴까?</span></h1>', gap(14),
        '<p class="note">발 자세 지수(FPI-6)</p>', gap(24),
        '<div class="grid3">'
        + ''.join(f'<div class="mini"><p>{t}</p></div>' for t in
                  ('① 발목 앞 뼈', '② 복사뼈 곡선', '③ 뒤꿈치 기울기', '④ 발 안쪽 볼록', '⑤ 아치 높이', '⑥ 뒤에서 본 발가락'))
        + '</div>', gap(36),
        '<div class="box" style="gap:10px">'
        '<p class="step">· 양발로 <span class="strong">편하게 선 자세</span>에서</p>'
        '<p class="step">· 발목 앞 뼈는 만지고, 나머지 5곳은 눈으로</p>'
        '<p class="step">· 항목마다 <span class="strong">−2 ~ +2점</span>, 6개를 더해요</p>'
        '<p class="step">· <span class="strong">양발 따로</span>, 다시 잴 땐 같은 사람이</p></div>', gap(24),
        '<p class="body">각도기가 아니라<br><span class="strong accent">눈과 손으로 매기는 점수</span>예요</p>', gap(20),
        '<p class="cite">Redmond et al., Clin Biomech 2006</p>']),
    # 4 FPI 점수 읽기
    ('kind-score center', [
        '<h1 class="headline">내 발 점수는<br><span class="accent">몇 점?</span></h1>', gap(28),
        '<div class="pin">' + f'<p style="left:{X(4)}px">평균 +4<br>▼</p>' + '</div>',
        '<div class="scale">' + seg(-12, 1, '#c9d3dc', '보통 범위보다 낮음', '#121416') + seg(1, 7, BLUE, '보통')
        + seg(7, 10, '#e9a23b', '회내') + seg(10, 12, RED, '') + '</div>',
        '<div class="ticks">' + tick(1, '+1') + tick(4, '+4') + tick(7, '+7') + tick(10, '+10') + '</div>', gap(6),
        '<p class="note">왼쪽 끝 −12 · 오른쪽 끝 +12 · <span style="color:#cc414a">■</span> +10 초과 &#39;고도 회내&#39;</p>', gap(30),
        '<p class="key">건강한 성인 평균은 +4<br><span class="accent">약간 회내가 \'보통\'</span>이에요</p>', gap(28),
        '<div class="box" style="gap:14px">'
        '<p class="body">이 구간은 다친 사람이 아니라<br><span class="strong">건강한 성인 619명</span>의 분포로 나눈 거예요</p>'
        '</div>', gap(28),
        '<p class="body">점수는 출발점일 뿐,<br>달릴 때 움직임은 <span class="strong">따로</span> 봐요</p>', gap(20),
        '<p class="cite">Redmond et al., J Foot Ankle Res 2008</p>']),
    # 5 달릴 때 보는 것
    ('kind-run center', [
        '<h1 class="headline">달릴 때 회내,<br><span class="accent">무엇을 볼까?</span></h1>', gap(40),
        slot(270, '사진 자리 — 착지 장면 예시(뒷모습)'), gap(30),
        '<div class="grid2">'
        + ''.join(f'<div class="cell"><p class="item">{a}</p><p class="note">{b}</p></div>' for a, b in
                  (('얼마나 꺾이나', '뒤꿈치 각도'), ('얼마나 빠르게', '꺾이는 속도'),
                   ('얼마나 오래', '꺾여 있는 시간'), ('정강이도 도나', '정강이 안쪽 회전')))
        + '</div>', gap(32),
        '<p class="key">숫자 하나가 아니라<br><span class="accent">여러 모습</span>을 함께 봐요</p>', gap(20),
        '<p class="cite">Flores & Morio, Front Sports Act Living 2026</p>']),
    # 6 유형 (검증 전)
    ('kind-types center', [
        '<h1 class="headline">러너마다<br><span class="accent">회내 모양</span>이 달라요</h1>', gap(40),
        '<p class="body">러너 424명의 달리기를 분석했더니<br>세 가지 패턴이 나왔어요</p>', gap(36),
        '<div class="grid3">'
        + ''.join(f'<div class="cell" style="padding:40px 10px"><p class="big accent">{n}</p><p class="item">{a}</p></div>' for n, a in
                  (('1', '빠르게<br>많이 움직임'), ('2', '깊이 꺾여<br>오래 머묾'), ('3', '전반적으로<br>적게 움직임')))
        + '</div>', gap(48),
        '<div class="box"><p class="body">이 연구는 <span class="strong warn">부상을 추적하지 않았어요</span><br>유형별 위험은 아직 몰라요</p></div>', gap(28),
        '<p class="note">유형은 서 있는 모습이 아니라 달리는 모습으로 나눴어요</p>', gap(20),
        '<p class="cite">Flores & Morio, Front Sports Act Living 2026</p>']),
    # 7 부상 연구 3개
    ('kind-injury center', [
        '<h1 class="headline">회내 발,<br><span class="accent">실제로 더 다쳤을까?</span></h1>', gap(12),
        '<div class="study"><p class="item">① 초보 러너 1년</p>'
        '<p class="note">1,000 km 달릴 때 첫 부상 수</p>'
        '<div class="bars" style="gap:8px;width:740px">' + bar('중립 발', 1.00, 1.0, 460, GRAY) + bar('회내 발', 0.63, 1.0, 460, BLUE) + '</div>'
        '<p class="body">회내 발의 첫 부상이 <span class="strong">오히려 적었어요</span></p></div>', gap(12),
        '<div class="sline"></div>', gap(12),
        '<div class="study"><p class="item">② 생활 러너 6개월</p>'
        '<p class="body">연구용 표준 러닝화를 신은 사람 중<br>회내 러너가 <span class="strong warn">더 다쳤어요</span> (예비 결과)</p></div>', gap(12),
        '<div class="sline"></div>', gap(12),
        '<div class="study"><p class="item">③ 연구 30편 종합</p>'
        '<p class="body">서 있는 발 자세와 부상, <span class="strong">뚜렷한 관련 없음</span></p></div>', gap(22),
        '<p class="key"><span class="accent">연구마다 결과가 달라요</span><br>회내만으로 부상을 단정할 수 없어요</p>', gap(14),
        '<p class="cite">Nielsen 2014 · Malisoux 2016 · Peterson 2022</p>']),
    # 8 달릴 때 회내가 하는 일
    ('kind-spring center', [
        '<h1 class="headline">달릴 때 회내는<br><span class="accent">무슨 일을 할까?</span></h1>', gap(22),
        '<div class="grid2">'
        '<div class="cell" style="padding:30px 16px"><p class="item accent">① 착지할 때</p><p class="body">발이 안쪽으로 구르고<br>아치가 <span class="strong">눌려요</span></p></div>'
        '<div class="cell" style="padding:30px 16px"><p class="item accent">② 밀어낼 때</p><p class="body">아치가 <span class="strong">다시 올라가며</span><br>땅을 밀어요</p></div>'
        '</div>', gap(20),
        '<div class="box" style="gap:8px">'
        '<p class="body">발 안쪽 후경골근 힘줄은 <span class="strong">고무줄처럼</span><br>디딜 때 늘어나고 떼기 전 짧아졌어요</p>'
        '<p class="note">맨발 걷기 실험 · 초음파와 모델로 추정</p></div>', gap(24),
        '<p class="key"><span class="accent">회내는 자연스럽고<br>필요한 동작이에요</span></p>', gap(20),
        '<p class="cite">Behling 2023 · Kelly 2016 · Maharaj 2016, 2017</p>']),
    # 9 마무리
    ('kind-end center', [
        '<h1 class="headline">서 있는 회내,<br><span class="accent">무조건 교정하지 마세요</span></h1>', gap(28),
        '<p class="body">발 모양만 보고 정하기 전에 함께 살펴보세요</p>', gap(22),
        '<div class="box" style="gap:10px">'
        '<p class="chk">☐ 어디가 아픈가요?</p>'
        '<p class="chk">☐ 최근 거리·강도를 갑자기 늘렸나요?</p>'
        '<p class="chk">☐ 예전에 다친 곳이 있나요?</p>'
        '<p class="chk">☐ 달릴 때 발과 몸은 어떻게 움직이나요?</p></div>', gap(26),
        '<p class="body">신발·깔창·자세 교정이<br><span class="strong">필요한 사람도 있어요 — 평가 다음에</span></p>', gap(26),
        '<p class="item">R스포츠재활센터는 이렇게 해요</p>', gap(10),
        '<p class="body">경력 인터뷰 → 통증·신체 평가 → 달리기 분석</p>', gap(20),
        '<p class="note">발 모양 때문에 걱정하는 러닝 친구에게 보내 주세요</p>']),
]
