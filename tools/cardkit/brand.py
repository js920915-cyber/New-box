"""카드 하단 로고 (대표 지정 2026-12-21).

홀수 장 = R스포츠재활센터 로고, 짝수 장 = Return to Sports 필기체 로고를 번갈아 넣는다.
위치·크기는 대표가 직접 넣은 최종본(미니멀 신발 PFP, 1536×1920)을 재서 1080×1350으로 옮긴 값:
  - 가로 가운데, 위쪽 y = 1267
  - R스포츠재활센터 너비 260px, Return to Sports 너비 230px
사용: build_tail.py에서  from brand import logo  →  logo(i)  를 FRAME 뒤에 붙인다.
사진은 data URI로 넣는다(헤드리스 렌더에서 파일 사진 decode가 멈추는 문제 회피).
"""
import base64
from pathlib import Path

BRAND = Path(__file__).resolve().parents[2] / 'templates' / 'brand'
LOGOS = {
    'odd': ('logo_rsports_kr.png', 260, 'R스포츠재활센터'),
    'even': ('logo_return_to_sports.png', 230, 'Return to Sports'),
}
TOP = 1267
_cache = {}


def _uri(name):
    if name not in _cache:
        _cache[name] = 'data:image/png;base64,' + base64.b64encode((BRAND / name).read_bytes()).decode()
    return _cache[name]


def logo(i):
    """i = 카드 번호(1부터). 홀수면 한글 로고, 짝수면 영문 필기체 로고."""
    name, w, alt = LOGOS['odd' if i % 2 else 'even']
    return (f'<img class="brand-logo" src="{_uri(name)}" alt="{alt}" '
            f'style="position:absolute;left:{540 - w / 2:.1f}px;top:{TOP}px;width:{w}px;height:auto;z-index:2">')
