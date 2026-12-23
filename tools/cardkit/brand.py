"""카드 하단 로고 (대표 지정 2026-12-21).

홀수 장 = R스포츠재활센터 로고, 짝수 장 = Return to Sports 필기체 로고를 번갈아 넣는다.
위치·크기는 대표가 직접 넣은 최종본(미니멀 신발 PFP, 1536×1920)을 재서 1080×1350으로 옮긴 값:
  - 가로 가운데, R스포츠재활센터 너비 260px
2026-12-23 대표 지적(로고 아래 선이 끊김): 로고 아래쪽을 y = 1303에 맞춰 테두리 선(y=1314)과 11px 띄운다.
  - Return to Sports 너비 230 → 210px (p 꼬리가 선에 닿던 것)
사용: build_tail.py에서  from brand import logo  →  logo(i)  를 FRAME 뒤에 붙인다.
사진은 data URI로 넣는다(헤드리스 렌더에서 파일 사진 decode가 멈추는 문제 회피).
"""
import base64
from pathlib import Path

BRAND = Path(__file__).resolve().parents[2] / 'templates' / 'brand'
LOGOS = {
    'odd': ('logo_rsports_kr.png', 260, 89 / 527, 'R스포츠재활센터'),
    'even': ('logo_return_to_sports.png', 210, 351 / 1606, 'Return to Sports'),
}
BOTTOM = 1303  # 테두리 선 y=1314보다 위. qa.js가 1306을 넘으면 오류로 잡는다
_cache = {}


def _uri(name):
    if name not in _cache:
        _cache[name] = 'data:image/png;base64,' + base64.b64encode((BRAND / name).read_bytes()).decode()
    return _cache[name]


def logo(i):
    """i = 카드 번호(1부터). 홀수면 한글 로고, 짝수면 영문 필기체 로고."""
    name, w, ratio, alt = LOGOS['odd' if i % 2 else 'even']
    return (f'<img class="brand-logo" src="{_uri(name)}" alt="{alt}" '
            f'style="position:absolute;left:{540 - w / 2:.1f}px;top:{BOTTOM - w * ratio:.1f}px;width:{w}px;height:auto;z-index:2">')
