"""카드 하단 로고 (대표 지정 2026-12-21).

홀수 장 = R스포츠재활센터 로고, 짝수 장 = Return to Sports 필기체 로고를 번갈아 넣는다.
위치·크기는 대표가 직접 넣은 최종본(미니멀 신발 PFP, 1536×1920)을 재서 1080×1350으로 옮긴 값:
  - R스포츠재활센터: 왼쪽 411.1, 위 1267.0, 너비 260px / Return to Sports: 왼쪽 427.3, 위 1266.3, 너비 230px
  - 한글 로고 색은 전 게시물처럼 불투명도 80%로 연하게 구운 logo_rsports_kr_card.png를 쓴다 (원본 logo_rsports_kr.png은 그대로 둠)
**이 값은 바꾸지 않는다** (2026-12-23 대표: "전 게시물들과 크기와 위치를 동일하게"). 영문 로고의 p 꼬리가 테두리 선에 닿는 것도 원래 디자인이다.
사용: build_tail.py에서  from brand import logo  →  logo(i)  를 FRAME 뒤에 붙인다.
사진은 data URI로 넣는다(헤드리스 렌더에서 파일 사진 decode가 멈추는 문제 회피).
"""
import base64
from pathlib import Path

BRAND = Path(__file__).resolve().parents[2] / 'templates' / 'brand'
LOGOS = {
    'odd': ('logo_rsports_kr_card.png', 411.1, 1267.0, 260, 'R스포츠재활센터'),
    'even': ('logo_return_to_sports.png', 427.3, 1266.3, 230, 'Return to Sports'),
}
_cache = {}


def _uri(name):
    if name not in _cache:
        _cache[name] = 'data:image/png;base64,' + base64.b64encode((BRAND / name).read_bytes()).decode()
    return _cache[name]


def logo(i):
    """i = 카드 번호(1부터). 홀수면 한글 로고, 짝수면 영문 필기체 로고."""
    name, x, y, w, alt = LOGOS['odd' if i % 2 else 'even']
    return (f'<img class="brand-logo" src="{_uri(name)}" alt="{alt}" '
            f'style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:auto;z-index:2">')
