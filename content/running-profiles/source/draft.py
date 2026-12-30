"""문구안 v3.1 시안: 1~13장. 3~9장은 부록 영상을 얹은 MP4. 거미줄 수치는 radar.json(원문 그림 1~5의 선을 좌표로 읽은 근삿값)."""
import json, math, sys, subprocess, re
from pathlib import Path
H=Path(__file__).resolve().parent; T=H.parent; sys.path.insert(0,str(T.parents[1]/'tools/cardkit'))
from brand import logo
R=json.load(open(H/'radar.json'))
AX=[('cadence',['Cadence']),('stance',['Stance','time']),('stiffness',['Vertical','stiffness']),('grf',['Peak','GRF']),('osc',['Vertical','oscillation']),('duty',['Duty factor']),('vsm',['Smoothness','(vertical)']),('apsm',['Smoothness','(AP)']),('latsm',['Smoothness','(lateral)'])]
C={'P1':'#4C9DFF','P2':'#35D08A','P3':'#FFD23F','P4':'#FF8A3C','P5':'#FF6FB5'}
D={'P1':'#1769D2','P2':'#12834F','P3':'#9A7400','P4':'#C9560B','P5':'#C22F7C'}
P={ # 제목 두 줄, 강조할 축, 설명, 연구진 제안
'P1':('스텝은 느긋하고,','발은 오래 닿아요',['cadence','stance','duty','grf'],'스텝이 느긋한데도 힘은 <b>낮은 편</b>',('이 그룹에서는 케이던스가<br>바꿔야 할 변수가 아닐 수도 있어요','땅에 더 오래 닿아서, 힘을 흡수할 시간이 더 많아요')),
'P2':('스텝은 빠르고,','위로는 덜 튀어요',['cadence','osc','duty','grf'],'움직임이 매끄럽고 힘도 <b>낮은 편</b>',('빠르고 효율적이고 정교해요<br>리듬도 좋고 움직임도 부드러워요','')),
'P3':('스텝은 느긋하고,','위아래로 많이 움직여요',['cadence','osc','stance','stiffness'],'다리는 덜 뻣뻣하고 힘은 <b>중간</b>',('케이던스를 올리는 연습에<br>가장 잘 반응할 것 같은 그룹이에요','규칙이라고 하진 말아 주세요. 아직 시험해 보지 않았어요')),
'P4':('위로 많이 튀고,','발은 짧게 닿아요',['osc','stance','duty','grf'],'다섯 유형 중 <b>가장 높게</b> 나왔어요',('소리를 크게 내지 말고 달려 보라고 하면<br>제가 본 러너들은 대개 덜 튀었어요','이런 연습은 선택지예요. 꼭 해야 하는 건 아니에요')),
'P5':('스텝은 빠르고,','다리는 뻣뻣한 편이에요',['cadence','stiffness','stance','osc'],'힘은 중간, 대신 <b>스텝 수가 많아요</b>',('달리는 모습을 꼭 바꾸지 않아도<br>몸에 맞춰 훈련할 수 있어요','힘을 흡수하고 탄성 에너지를 감당하도록 몸을 훈련해요'))}
CSS=re.search(r'<style>(.*?)</style>',(T.parent/'running-style-injury/source/02.html').read_text(encoding='utf8'),re.S).group(1)+'''
.card{padding:66px 70px 98px}.tag{font-size:36px;font-weight:850;color:#fff;border-radius:40px;padding:4px 30px;line-height:1.3}
.h2{font-size:64px;font-weight:850;line-height:1.2;letter-spacing:-.035em;margin-top:12px}
.panel{position:relative;width:940px;height:590px;border-radius:26px;overflow:hidden;background:#10232f;margin-top:20px;flex:none}
.panel img{position:absolute;mix-blend-mode:lighten}.panel svg{position:absolute;inset:0}
.d{font-size:42px;font-weight:500;line-height:1.32;letter-spacing:-.03em;margin-top:18px}.d b{font-weight:850}
.sug{margin-top:16px;width:940px;border-radius:20px;background:var(--tint);padding:12px 20px}.sug .a{font-size:30px;font-weight:700;color:var(--muted)}.sug .b{font-size:41px;font-weight:850;letter-spacing:-.035em;line-height:1.3}
.src{font-size:24px;color:#7b838d;margin-top:8px;font-weight:500;letter-spacing:-.02em}
.st{display:flex;gap:20px;margin-top:34px}.st>div{width:293px;height:330px;border-radius:24px;padding-top:34px}.st .n{font-size:120px;font-weight:850;line-height:1}.st .ar{font-size:92px;line-height:1;font-weight:850}.st .t{font-size:44px;font-weight:800;margin-top:14px;letter-spacing:-.03em}.st .c{font-size:36px;font-weight:650;margin-top:4px;color:var(--muted)}
'''
FR='<svg class="card-frame" width="1080" height="1350"><rect x="35" y="35" width="1010" height="1280" rx="28" fill="none" stroke="#D0DCE5" stroke-width="2"/></svg>'
def page(n,body): (H/f'draft{n:02d}.html').write_text(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body><article class="card">{FR}{logo(n)}{body}</article></body></html>',encoding='utf8')
def radar(p,cx=596,cy=274,RR=164):
    q=lambda i,z:(cx+RR*(.2+.8*(z+2)/4)*math.cos(math.radians(-108+40*i)),cy+RR*(.2+.8*(z+2)/4)*math.sin(math.radians(-108+40*i)))
    pt=lambda zs:' '.join(f'{x:.1f},{y:.1f}' for x,y in(q(i,z) for i,z in enumerate(zs)))
    s='<svg width="940" height="590" font-family="Noto Sans KR">'
    for z in(2,1,0,-1,-2): s+=f'<polygon points="{pt([z]*9)}" fill="{"#1b5d74" if z>0 else "#1a6c80"}" fill-opacity=".20" stroke="{"#fff" if z==0 else "#7fb6c6"}" stroke-opacity="{.9 if z==0 else .35}" stroke-width="{2.5 if z==0 else 1.2}" {"stroke-dasharray=\'9 7\'" if z==0 else ""}/>'
    zs=[R[p][a] for a,_ in AX]; s+=f'<polygon points="{pt(zs)}" fill="{C[p]}" fill-opacity=".34" stroke="{C[p]}" stroke-width="5" stroke-linejoin="round"/>'
    for i,(a,l) in enumerate(AX):
        k=a in P[p][2]; x,y=q(i,zs[i]); s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{10 if k else 5}" fill="{"#fff" if k else C[p]}" stroke="{C[p]}" stroke-width="4"/>'
        t=math.radians(-108+40*i); lx,ly=cx+(RR+26)*math.cos(t),cy+(RR+(34 if abs(math.sin(t))>.8 else 26))*math.sin(t)
        an='middle' if abs(math.cos(t))<.35 else('start' if math.cos(t)>0 else 'end'); fs=31 if k else(22 if a in('vsm','apsm','latsm') else 26); L=list(l)
        if k: L[-1]+=' ▲' if zs[i]>0 else ' ▼'
        lh=fs*1.2; y0=ly-(len(L)-1)*lh/2+fs*.35
        if math.sin(t)<-.8: y0=ly-(len(L)-1)*lh
        if math.sin(t)>.8: y0=ly+fs*.7
        for j,w in enumerate(L): s+=f'<text x="{lx:.0f}" y="{y0+j*lh:.0f}" text-anchor="{an}" font-size="{fs}" font-weight="{850 if k else 500}" letter-spacing="-1" fill="{C[p] if k else "#b9cdd6"}">{w}</text>'
    return s+'<text x="596" y="526" text-anchor="middle" font-size="22" font-weight="500" fill="#dbe8ee">흰 점선 = 79명 평균 · 바깥으로 갈수록 높아요</text></svg>'
N={'P1':12,'P2':16,'P3':15,'P4':14,'P5':22}                      # 표 1 인원
F={'P1':2.23,'P2':2.24,'P3':2.32,'P4':2.43,'P5':2.31}            # 표 1 최대 지면반력 중앙값(체중의 배수, 계산값)
CSS+='''.fr{display:flex;gap:12px;margin-top:9px}.fr>div{width:178px;border-radius:16px;background:#f1f3f5;padding:5px 0 7px;color:#5b6570}.fr .p{font-size:26px;font-weight:750;line-height:1.2}.fr .v{font-size:40px;font-weight:850;line-height:1.12;letter-spacing:-.02em}
.lt p{text-align:left}
.cap{font-size:27px;font-weight:650;color:var(--muted);margin-top:5px;letter-spacing:-.025em}
.bub{width:850px;border-radius:30px;padding:20px 38px;font-size:46px;font-weight:650;letter-spacing:-.03em;text-align:left;line-height:1.3}.bub b{font-weight:850}
.row{display:flex;width:900px;text-align:left;padding:12px 0;border-bottom:2px solid #e3e9ee;font-size:39px;letter-spacing:-.035em;line-height:1.28;align-items:center;justify-content:flex-start}.row p{text-align:left}.row .q{width:225px;font-weight:850;color:var(--blue,#0b78d0);flex:none}.row .w{font-weight:650}
'''
CSS+='''.ft{font-size:35px;font-weight:650;letter-spacing:-.03em;margin-top:12px;line-height:1.25}.ft b{font-weight:850}
.fb{display:flex;gap:16px;width:940px;margin-top:8px}.big{width:352px;height:124px;border-radius:20px;color:#fff;padding-top:8px}.big .x{font-size:36px;font-weight:850;letter-spacing:-.03em;line-height:62px}.big .y{font-size:29px;font-weight:650;letter-spacing:-.025em;line-height:1.25}
.rt{width:572px}.dd{font-size:35px;font-weight:650;letter-spacing:-.035em;line-height:44px}.dd b{font-weight:850}
.rt .fr{gap:8px;margin-top:6px}.rt .fr>div{width:108px;padding:4px 0 6px;border-radius:14px}.rt .fr .p{font-size:22px}.rt .fr .v{font-size:29px}
.qt{width:940px;margin-top:12px;background:var(--tint);border-radius:20px;padding:12px 20px 14px}.ql{font-size:27px;font-weight:800;letter-spacing:-.025em;line-height:1.25}.qq{font-size:39px;font-weight:850;letter-spacing:-.035em;line-height:1.27;margin-top:3px}.qs{font-size:29px;font-weight:650;color:var(--muted);letter-spacing:-.03em;line-height:1.3;margin-top:4px}
'''
for i,p in enumerate(P):
    a,b,_,d,g=P[p]
    fr=''.join(f'<div style="{"background:"+D[p]+";color:#fff" if k==p else ""}"><p class="p">{k}</p><p class="v">{v:.2f}배</p></div>' for k,v in F.items())
    q,sub=g
    page(4+i,f'''<p class="tag" style="background:{D[p]};margin-top:-14px">{p} · 79명 중 {N[p]}명</p><h1 class="h2" style="font-size:58px;margin-top:4px">{a}<br><span style="color:{D[p]}">{b}</span></h1><div class="panel" style="margin-top:10px;height:540px">{radar(p)}</div>
<p class="ft">한 발 디딜 때, 땅에서 받는 <b>가장 큰 힘</b></p>
<div class="fb"><div class="big" style="background:{D[p]}"><p class="x">몸무게의 <span style="font-size:54px">{F[p]:.2f}배</span></p><p class="y">60kg이면 약 {F[p]*60:.0f}kg의 힘</p></div><div class="rt"><p class="dd">{d}</p><div class="fr">{fr}</div></div></div>
<div class="qt" style="border-color:{D[p]}"><p class="ql" style="color:{D[p]}">{"논문 저자의 말" if p=="P2" else "꼭 바꿔야 할까? 논문 저자의 말"}</p><p class="qq">“{q.replace("“","‘").replace("”","’")}”</p>{f'<p class="qs">“{sub}”</p>' if sub else '<p class="qs">이 유형에는 바꾸라고 제안한 것이 없어요</p>'}</div>
<p class="src" style="font-size:20px;margin-top:7px">Leporace et al., Sports Health 2026: 표 1(힘은 계산한 추정값, 중앙값), 그림 {i+1}, 부록 영상 · 저자 인터뷰(번역)</p>''')
page(1,'''<div style="height:22px"></div><h1 class="h2" style="font-size:92px;line-height:1.16">이상적인 러닝 자세,<br><span class="accent">정말 있을까?</span></h1><p class="d" style="font-size:44px;margin-top:20px">러너 79명의 달리기를 들여다본 연구</p>
<div style="margin-top:38px;width:930px;height:720px;border-radius:14px;overflow:hidden;box-shadow:0 18px 50px rgba(15,35,55,.26),0 0 0 1.5px #d5dde4;position:relative;background:#fff"><img src="../assets/paper/cover.png" style="width:930px;display:block"></div>
<p class="src" style="margin-top:20px">Leporace et al., Sports Health 2026;18(1):222-229</p>''')
page(2,'''<div style="height:34px"></div><h1 class="h2" style="font-size:80px">같은 움직임을 봤는데<br><span class="accent">연구마다 말이 달라요</span></h1>
<p class="d" style="margin-top:28px"><b>장경인대증후군(무릎 바깥쪽 통증)</b>을 겪은 러너는<br>달릴 때 허벅지가 안쪽으로 더 모일까?</p>
<div class="bub" style="background:#fdeeee;margin:34px 60px 0 0">어떤 연구는 “네, <b class="warn">더 모여요</b>”</div>
<div class="bub" style="background:#eaf4fd;margin:20px 0 0 60px">다른 연구는 “아니요, 오히려 <b class="accent">덜 모여요</b>”</div>
<div class="bub" style="background:#f1f3f5;margin:20px 60px 0 0">또 다른 연구는 “<b>차이를 못 찾았어요</b>”</div>
<p class="key" style="margin-top:46px;line-height:1.35">그래서 <span class="accent">움직임 하나만</span> 보고<br>좋다, 나쁘다 말하기 어려워요</p>
<p class="src" style="margin-top:24px">Willwacher et al., Sports Med 2022 (체계적 고찰)</p>''')
lab=''.join(f'<div style="position:absolute;left:{188*k}px;width:188px;bottom:14px;text-align:center;color:#fff"><p style="font-size:38px;font-weight:850;color:{C[p]};line-height:1.15">{p}</p><p style="font-size:29px;font-weight:650;line-height:1.2">{N[p]}명</p></div>' for k,p in enumerate(P))
page(3,f'''<h1 class="h2" style="font-size:68px">그래서 이번엔<br><span class="accent">움직임 9가지를 한꺼번에</span> 봤어요</h1>
<div style="margin-top:22px"><div class="row"><p class="q">누구를?</p><p class="w">취미로 달리는 러너 <b>79명</b></p></div><div class="row"><p class="q">몸 상태는?</p><p class="w">최근 1년, 러닝으로 다리가 아파<br><b>일주일 이상 쉬거나 줄인 적 없음</b></p></div><div class="row" style="border:0"><p class="q">어떻게?</p><p class="w">모두 <b>같은 속도</b>로 달리기(시속 10.5km)</p></div></div>
<div class="panel" style="height:440px;margin-top:20px">{lab}</div>
<p class="key" style="margin-top:32px;font-size:54px">달리는 모습이 <span class="accent">다섯 가지</span>로 나뉘었어요</p>
<p class="src">Leporace et al., Sports Health 2026: 표 1, 부록 영상</p>''')
# ---- 9~13장
page(9,f'''<div style="height:30px"></div><p class="d" style="font-size:50px">그래서, 정답은 뭐였을까요?</p><h1 class="h2" style="font-size:96px;margin-top:14px">틀린 달리기는<br><span class="accent">없어요</span></h1>
<div class="panel" style="height:440px;margin-top:40px">{lab}</div>
<p class="d" style="font-size:47px;margin-top:40px;line-height:1.4">최근 1년, 아파서 오래 쉬거나 줄인 적 없는<br>러너들도 달리는 모습은 <b>다섯 가지</b>로 달랐어요</p>
<p class="src" style="margin-top:20px">Leporace et al., Sports Health 2026: 부록 영상 · 논문 저자 인터뷰</p>''')
def ring(x,y,r,c): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" fill-opacity=".22" stroke="{c}" stroke-width="6"/>'
page(10,f'''<div style="height:18px"></div><h1 class="h2" style="font-size:80px">자세를 바꾸면<br><span class="accent">부담이 사라질까요?</span></h1>
<p class="d" style="font-size:46px;margin-top:20px">사라지기보다 <b>다른 곳으로 옮겨 가요</b></p>
<div class="panel" style="height:600px;margin-top:30px"><img src="../assets/photos/p1.png" style="left:-60px;top:-775px;width:930px">
<svg width="940" height="600" font-family="Noto Sans KR"><defs><marker id="m" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.2" markerHeight="4.2" orient="auto"><path d="M0 0L10 5L0 10z" fill="#fff"/></marker></defs>
{ring(498,165,58,"#4C9DFF")}{ring(438,300,52,"#FF6B6B")}{ring(428,392,34,"#FF6B6B")}
<path d="M566 178C640 230 610 330 508 330" fill="none" stroke="#fff" stroke-width="8" marker-end="url(#m)"/>
<text x="622" y="150" font-size="46" font-weight="850" fill="#7DB8FF">무릎 쪽</text><text x="622" y="200" font-size="38" font-weight="650" fill="#fff">부담이 줄 수 있고</text>
<text x="622" y="370" font-size="40" letter-spacing="-2" font-weight="850" fill="#FF9090">종아리·아킬레스건</text><text x="622" y="420" font-size="38" font-weight="650" fill="#fff">더 일하게 돼요</text></svg></div>
<p class="d" style="font-size:44px;margin-top:28px">뒤꿈치 → <b>앞꿈치 착지</b>로 바꿨을 때</p><p class="src" style="margin-top:12px">논문 저자 인터뷰 · 참고: Kulmala et al., 2013(착지가 다른 선수들 비교)</p>''')
def step(k,img,pos,a,b,on): return f'''<div style="display:flex;align-items:center;gap:34px;width:940px;margin-top:22px;border-radius:26px;overflow:hidden;background:{"#eaf4fd" if on else "#f4f6f8"};height:232px"><div style="width:330px;height:232px;overflow:hidden;flex:none;position:relative;border-radius:26px"><img src="../assets/photos/{img}.jpg" style="position:absolute;{pos}"></div><div class="lt"><p style="font-size:34px;font-weight:850;color:#0b78d0;line-height:1.2">{k}</p><p style="font-size:50px;font-weight:850;letter-spacing:-.035em;line-height:1.25">{a}</p><p style="font-size:36px;font-weight:650;color:#5b6570;letter-spacing:-.03em;line-height:1.3">{b}</p></div></div>'''
page(11,'<h1 class="h2" style="font-size:80px;margin-top:4px">그럼 아플 때는?<br><span class="accent">이 순서로</span> 살펴봐요</h1><div style="height:14px"></div>'
 +step('먼저','watch','width:420px;left:-60px;top:-20px','훈련량과 강도 조절','얼마나, 얼마나 세게 뛰었는지',1)+step('다음','strength','width:420px;left:-60px;top:-28px','근력과 몸 쓰는 법','달리기를 버틸 몸 만들기',1)+step('필요할 때','easy','width:400px;left:-20px;top:-18px','자세 바꾸기','근력 훈련과 함께 하기도 해요',1)
 +'<p class="d" style="font-size:35px;margin-top:24px;color:#5b6570;line-height:1.4">스텝이 느리고 충격이 큰 <b>초보 러너</b>는<br>스텝 수를 일찍 바꿔 보기도 해요</p><p class="src" style="margin-top:14px">논문 저자가 인터뷰에서 소개한 방법</p>')
def chk(n,y,a,b): return f'<div class="lt" style="position:absolute;left:440px;top:{y}px;width:480px;text-align:left;color:#fff"><p style="font-size:43px;font-weight:850;letter-spacing:-.035em;line-height:1.25"><span style="color:#FFD23F">{n}</span> {a}</p><p style="font-size:34px;font-weight:500;color:#c9dbe4;letter-spacing:-.03em;line-height:1.35;padding-left:42px">{b}</p></div>'
page(12,f'''<div style="height:18px"></div><h1 class="h2" style="font-size:80px">통증이 반복된다면<br><span class="accent">더 꼼꼼하게</span> 따져 봐요</h1>
<div class="panel" style="height:640px;margin-top:36px"><img src="../assets/photos/p2.png" style="left:-60px;top:-30px;width:470px"><svg width="940" height="640">{ring(184,335,40,"#FFD23F")}{ring(224,445,34,"#FFD23F")}{ring(202,585,32,"#FFD23F")}</svg>
{chk(1,60,"함께 살펴봐요","최근 훈련과 달리는 모습")}{chk(2,235,"하나만 살짝 바꿔요","달릴 수 있는 날, 비슷한 속도로<br>움직임 하나만")}{chk(3,440,"반응을 봐요","그때 덜 아픈지<br>다른 데가 불편해지지 않는지")}</div>
<p class="key" style="margin-top:40px;font-size:58px">그 <span class="accent">반응이 단서</span>가 돼요</p>''')
# 퍼즐: 3x2칸, 옆 칸과 맞물리는 혹
def puzzle(W=940,Hh=600):
    w,h=W/3,Hh/2; k=34; o=''
    def edge(x1,y1,x2,y2,t):
        dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; nx,ny=uy*t,-ux*t; m=L/2
        q=lambda a,b:f'{x1+ux*a+nx*b:.1f} {y1+uy*a+ny*b:.1f}'
        if not t: return f'L{x2:.1f} {y2:.1f}'
        return f'L{q(m-k*.6,0)}C{q(m-k*.3,k*.5)} {q(m-k*1.3,k*1.5)} {q(m,k*1.6)}C{q(m+k*1.3,k*1.5)} {q(m+k*.3,k*.5)} {q(m+k*.6,0)}L{x2:.1f} {y2:.1f}'
    T_=['자세','훈련량','잠','먹는 것','근력','재미 ♥']
    for r in range(2):
        for c in range(3):
            x,y=c*w,r*h; i=r*3+c
            d=f'M{x} {y}'+edge(x,y,x+w,y,0 if r==0 else (1 if c%2 else -1))+edge(x+w,y,x+w,y+h,0 if c==2 else (1 if r==0 else -1))+edge(x+w,y+h,x,y+h,0 if r==1 else (-1 if c%2 else 1))+edge(x,y+h,x,y,0 if c==0 else (-1 if r==0 else 1))+'Z'
            o+=f'<path d="{d}" fill="{"#0b78d0" if i==0 else "#0d2233"}" fill-opacity="{.86 if i==0 else .30}" stroke="#fff" stroke-width="7" stroke-linejoin="round"/><text x="{x+w/2:.0f}" y="{y+h*(.66 if r==0 else .55)+14:.0f}" text-anchor="middle" font-size="58" font-weight="850" letter-spacing="-2" fill="#fff" style="paint-order:stroke;stroke:rgba(8,25,40,.45);stroke-width:7px">{T_[i]}</text>'
    return f'<svg width="{W}" height="{Hh}" font-family="Noto Sans KR">{o}</svg>'
page(13,f'''<div style="height:22px"></div><h1 class="h2" style="font-size:88px">자세는<br><span class="accent">퍼즐 한 조각</span>이에요</h1>
<div class="panel" style="height:600px;margin-top:36px;border-radius:0"><img src="../assets/photos/easy.jpg" style="width:940px;top:-10px;left:0;mix-blend-mode:normal">{puzzle()}</div>
<p class="d" style="font-size:44px;margin-top:32px">훈련량, 잠, 먹는 것, 내 몸의 힘도 함께 봐야 해요</p><p class="key warn" style="margin-top:26px;font-size:60px">아프지 말고 재밌게 뛰세요 ♥</p>''')
from concurrent.futures import ThreadPoolExecutor
def shot(n): subprocess.run(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--virtual-time-budget=4000','--window-size=1080,1350',f'--user-data-dir={Path(sys.argv[1])/str(n)}',f'--screenshot={T}/draft/{n:02d}.png',(H/f'draft{n:02d}.html').as_uri()],capture_output=True,timeout=50)
with ThreadPoolExecutor(4) as e: ONLY=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 and sys.argv[2][0].isdigit() else list(range(1,14)); list(e.map(shot,ONLY))
# 영상 얹기: 검은 배경은 비치게(밝은 쪽 선택), 가장자리는 흐리게
import numpy as np
from PIL import Image
VW,VH=560,700
def clip(p,w,h):
    r=subprocess.run(['ffmpeg','-v','error','-i',str(T/f'assets/video/{p.lower()}.mp4'),'-vf',f'scale={w}:{h}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    yy,xx=np.mgrid[0:h,0:w]; u=np.abs(xx/(w-1)*2-1); v=np.abs(yy/(h-1)*2-1)
    m=np.clip((1-(u**5+v**5)**.2)/.10,0,1)[...,None]
    return np.frombuffer(r,np.uint8).reshape(-1,h,w,3).astype(np.float32)*m
PANEL=np.array([0x10,0x23,0x2f],np.uint8)
def video(n):
    base=np.array(Image.open(T/f'draft/{n:02d}.png').convert('RGB'))
    d=(H/f'draft{n:02d}.html').read_text(encoding='utf8'); dark=base[:,:,0].astype(int)+base[:,:,1]+base[:,:,2]<200
    top=int(np.argmax(dark[:,90:200].mean(1)>.95))   # 패널 위쪽 y
    if n in(3,9): L=[(clip(p,272,340),70+188*k-42,top+6) for k,p in enumerate(P)]; tot=246
    else: L=[(clip(list(P)[n-4],400,500),{"P2":66,"P5":78}.get(list(P)[n-4],40),top+20)]; tot=len(L[0][0])*3
    # PPTX에 넣을 조각 영상
    X0=min(max(x,72) for c,x,y in L); Y0=min(y for c,x,y in L); X1=min(1008,max(x+c.shape[2] for c,x,y in L)); Y1=max(y+c.shape[1] for c,x,y in L); X0,Y0,X1=(80,Y0+4,1000) if n in(3,9) else(X0,Y0,X1); X1-=(X1-X0)%2; Y1-=(Y1-Y0)%2
    json.dump([int(X0),int(Y0),int(X1-X0),int(Y1-Y0)],open(T/f'assets/video/card{n:02d}.json','w'))
    fp=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{X1-X0}x{Y1-Y0}','-r','30000/1001','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(T/f'assets/video/card{n:02d}.mp4')],stdin=subprocess.PIPE)
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1350','-r','30000/1001','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(T/f'draft/{n:02d}.mp4')],stdin=subprocess.PIPE)
    for t in range(tot):
        f=base.copy()
        for c,x,y in L:
            q=c[t%len(c)]; x0=max(x,72); q=q[:,x0-x:]; h,w=q.shape[:2]; r=f[y:y+h,x0:x0+w]; r[:]=np.maximum(r,q.astype(np.uint8))
        g=np.broadcast_to(PANEL,(1350,1080,3)).copy()
        for c,x,y in L:
            q=c[t%len(c)]; x0=max(x,72); q=q[:,x0-x:]; h,w=q.shape[:2]; w=min(w,1080-x0); g[y:y+h,x0:x0+w]=np.maximum(g[y:y+h,x0:x0+w],q[:,:w].astype(np.uint8))
        g=g[Y0:Y1,X0:X1]; fp.stdin.write(g.tobytes())
        if t==0: Image.fromarray(g).save(T/f'assets/video/card{n:02d}.png')
        if t==0: Image.fromarray(f).save(T/f'draft/{n:02d}.png')
        ff.stdin.write(f.tobytes())
    ff.stdin.close(); ff.wait(); fp.stdin.close(); fp.wait()
with ThreadPoolExecutor(3) as e: list(e.map(video,[n for n in range(3,10) if n in ONLY]))
W=Image.new('RGB',(2240,2750),'gray')
for k,n in enumerate(range(6 if len(sys.argv)>2 else 1,14)): W.paste(Image.open(T/f'draft/{n:02d}.png').convert('RGB').resize((540,675)),((k%4)*560,(k//4)*690))
W.save(Path(sys.argv[1])/'d.png')
