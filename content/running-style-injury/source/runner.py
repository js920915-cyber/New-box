"""다섯 러닝 스타일 러너 그림(SVG). 각도: 수직 아래 0도, 앞(+)·뒤(-). 원작 도형(외부 그림 사용 없음)."""
from math import sin, cos, radians as R, hypot, atan2, pi

L = dict(thigh=98, shin=96, torso=112, uarm=60, farm=56, foot=44)
# th/kf = 허벅지 각도/무릎 굽힘, n=앞쪽(가까운) 다리, f=먼 다리, ft=발 각도(0=수평, +는 발끝 들림)
POSES = {
    'bounce': dict(lean=7,  n=(48, 78, 8), f=(-24, 62, -50), air=62),
    'push':   dict(lean=12, n=(60, 72, 14), f=(-36, 10, -48), air=0),
    'stick':  dict(lean=6,  n=(20, 34, 0), f=(-14, 76, -62), air=0),
    'hop':    dict(lean=5,  n=(26, 50, 2), f=(-12, 46, -34), air=16),
    'sit':    dict(lean=8,  n=(42, 66, 8), f=(-24, 14, -38), air=0),
}


def _pt(p, a, l):
    return (p[0] + l * sin(R(a)), p[1] + l * cos(R(a)))


def _limb(p, q, r1, r2, fill):
    d = hypot(q[0] - p[0], q[1] - p[1]) or 1
    nx, ny = -(q[1] - p[1]) / d, (q[0] - p[0]) / d
    pts = [(p[0] + nx * r1, p[1] + ny * r1), (q[0] + nx * r2, q[1] + ny * r2),
           (q[0] - nx * r2, q[1] - ny * r2), (p[0] - nx * r1, p[1] - ny * r1)]
    s = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return (f'<polygon points="{s}" fill="{fill}"/><circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r1}" fill="{fill}"/>'
            f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{r2}" fill="{fill}"/>')


def _leg(hip, th, kf, ft, skin, shorts, shoe, sole):
    k = _pt(hip, th, L['thigh']); a = _pt(k, th - kf, L['shin'])
    mid = _pt(hip, th, L['thigh'] * .52)
    o = _limb(hip, k, 21, 14, skin) + _limb(k, a, 14.5, 8, skin) + _limb(hip, mid, 23, 21, shorts)
    # 신발: 발목 기준, 발끝 방향 +x, ft만큼 회전(+ = 발끝 위)
    o += (f'<g transform="translate({a[0]:.1f},{a[1]:.1f}) rotate({-ft})">'
          f'<path d="M-15,-8 Q-19,6 -17,15 L45,15 Q48,6 34,1 Q18,-3 11,-10 Z" fill="{shoe}"/>'
          f'<path d="M-18,13 L46,13 Q47,21 40,21 L-14,21 Q-19,20 -18,13 Z" fill="{sole}"/></g>')
    t = R(-ft)
    lows = [a[1] + x * sin(t) + y * cos(t) for x, y in ((-14, 21), (42, 21), (46, 13))]
    return o, max(lows)


def runner(style, shirt='#0879d8', mono=None):
    """원점 = 엉덩이. 반환 (svg조각, 발바닥 최저 y)."""
    p = POSES[style]
    c = (lambda x: mono or x)
    skin, skin2, shorts, shorts2 = c('#f0bf9c'), c('#d9a27d'), c('#252b33'), c('#171b20')
    shoe, sole, hair = c('#ffffff') if mono else '#e5484d', c('#30363d'), c('#2b211c')
    if mono: shoe = mono
    hip = (0, 0)
    neck = _pt(hip, 180 - p['lean'], L['torso'])
    sh = _pt(hip, 180 - p['lean'], L['torso'] - 12)
    head = _pt(neck, 180 - p['lean'] - 6, 40)

    def arm(up, bend, sk, sl):
        e = _pt(sh, up, L['uarm']); h = _pt(e, up + bend, L['farm'])
        m = _pt(sh, up, L['uarm'] * .6)
        return _limb(sh, e, 12, 9.5, sk) + _limb(e, h, 9.5, 7, sk) + f'<circle cx="{h[0]:.1f}" cy="{h[1]:.1f}" r="10" fill="{sk}"/>' + _limb(sh, m, 14.5, 13.5, sl)
    n, f = p['n'], p['f']
    amp = max(18, min(48, (n[0] - f[0]) * .5))
    far, lf = _leg(hip, *f, skin2, shorts2, c('#b8353a'), sole)
    near, ln = _leg(hip, *n, skin, shorts, shoe, sole)
    dark = mono or _shade(shirt)
    o = arm(amp, 92, skin2, dark) + far
    o += _limb(neck, head, 10, 10, skin)
    o += _limb(hip, sh, 23, 29, c(shirt))
    o += near
    o += (f'<ellipse cx="{head[0]:.1f}" cy="{head[1]:.1f}" rx="25" ry="28" fill="{skin}"/>'
          f'<path d="M{head[0]-26:.1f},{head[1]+8:.1f} Q{head[0]-32:.1f},{head[1]-32:.1f} {head[0]+2:.1f},{head[1]-32:.1f} Q{head[0]+24:.1f},{head[1]-30:.1f} {head[0]+25:.1f},{head[1]-8:.1f} Q{head[0]+4:.1f},{head[1]-16:.1f} {head[0]-8:.1f},{head[1]-8:.1f} Q{head[0]-12:.1f},{head[1]+4:.1f} {head[0]-14:.1f},{head[1]+14:.1f} Z" fill="{hair}"/>')
    o += arm(-amp, 88, skin, dark if not mono else mono)
    return o, max(lf, ln)


def _shade(h, k=.8):
    v = [int(int(h[i:i + 2], 16) * k) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(v)


def place(style, x, ground, s=1, shirt='#0879d8', mono=None):
    """땅 높이 ground에 맞춰 놓는다. air만큼 뜬다."""
    o, low = runner(style, shirt, mono)
    y = ground - (low + POSES[style]['air']) * s
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">{o}</g>'


if __name__ == '__main__':
    cs = dict(bounce='#4f8fa3', push='#f59e1b', stick='#3aa655', hop='#e8799a', sit='#8a94a3')
    b = ''.join(place(k, 160 + i * 300, 460, 1, c) + place(k, 160 + i * 300, 960, 1, c, '#111') for i, (k, c) in enumerate(cs.items()))
    open('/dev/stdout', 'w') if 0 else print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1560 1000" width="1560" height="1000"><rect width="1560" height="1000" fill="#fff"/><path d="M0 460H1560M0 960H1560" stroke="#999" stroke-width="3"/>{b}</svg>')
