import sys as _sys
_sys.path.insert(0, str(KIT))
from brand import logo  # 하단 로고: 홀수 R스포츠재활센터 / 짝수 Return to Sports

for i, (kind, parts) in enumerate(CARDS, 1):
    html = (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>미니멀 신발 PFP {i:02d}</title><style>{CSS}</style></head>'
            f'<body><article class="card {kind}">{FRAME}{"".join(parts)}{logo(i)}</article>{SCRIPTS}</body></html>')
    (HERE / f'{i:02d}.html').write_text(html, encoding='utf-8')
print(f'{len(CARDS)} cards')
