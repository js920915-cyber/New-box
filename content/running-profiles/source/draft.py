"""문구안 v3.1 시안: 1~8장. 3~8장은 부록 영상을 얹은 MP4. 거미줄 수치는 radar.json(원문 그림 1~5의 선을 좌표로 읽은 근삿값)."""
import json, math, sys, subprocess, re
from pathlib import Path
H=Path(__file__).resolve().parent; T=H.parent; sys.path.insert(0,str(T.parents[1]/'tools/cardkit'))
from brand import logo
R=json.load(open(H/'radar.json'))
AX=[('cadence',['케이던스']),('stance',['발 닿는','시간']),('stiffness',['다리','뻣뻣함']),('grf',['최대 힘','(추정)']),('osc',['위아래','움직임']),('duty',['듀티팩터']),('vsm',['매끄러움','(위아래)']),('apsm',['매끄러움','(앞뒤)']),('latsm',['매끄러움','(좌우)'])]
C={'P1':'#4C9DFF','P2':'#35D08A','P3':'#FFD23F','P4':'#FF8A3C','P5':'#FF6FB5'}
D={'P1':'#1769D2','P2':'#12834F','P3':'#9A7400','P4':'#C9560B','P5':'#C22F7C'}
P={ # 제목 두 줄, 강조할 축, 설명, 연구진 제안
'P1':('스텝은 느긋하고,','발은 오래 닿아요',['cadence','stance','duty','grf'],'케이던스가 낮은데도 최대 힘은 <b>낮은 편</b>','케이던스, 굳이 안 올려도 될 수 있어요'),
'P2':('스텝은 빠르고,','위로는 덜 튀어요',['cadence','osc','duty','grf'],'움직임이 매끄럽고 최대 힘도 <b>낮은 편</b>','이 유형에는 따로 제안한 게 없어요'),
'P3':('스텝은 느긋하고,','위아래로 많이 움직여요',['cadence','osc','stance','stiffness'],'다리는 덜 뻣뻣하고 최대 힘은 <b>중간</b>','케이던스를 올리는 연습이 어울릴 수 있어요'),
'P4':('위로 많이 튀고,','발은 짧게 닿아요',['osc','stance','duty','grf'],'최대 힘이 다섯 유형 중 <b>가장 높게</b> 나왔어요','덜 튀고, 발을 더 오래 딛고, 부드럽게 뛰는 연습'),
'P5':('스텝은 빠르고,','다리는 뻣뻣한 편이에요',['cadence','stiffness','stance','osc'],'최대 힘은 중간, 대신 <b>스텝 수가 많아요</b>','디딜 때 다리의 뻣뻣함을 조절하는 훈련')}
CSS=re.search(r'<style>(.*?)</style>',(T.parent/'running-style-injury/source/02.html').read_text(encoding='utf8'),re.S).group(1)+'''
.card{padding:66px 70px 98px}.tag{font-size:36px;font-weight:850;color:#fff;border-radius:40px;padding:4px 30px;line-height:1.3}
.h2{font-size:64px;font-weight:850;line-height:1.2;letter-spacing:-.035em;margin-top:12px}
.panel{position:relative;width:940px;height:590px;border-radius:26px;overflow:hidden;background:radial-gradient(circle at 66% 50%,#17384a 0,#0f1f2b 52%,#0b1822 100%);margin-top:20px;flex:none}
.panel img{position:absolute;mix-blend-mode:lighten}.panel svg{position:absolute;inset:0}
.d{font-size:42px;font-weight:550;line-height:1.32;letter-spacing:-.03em;margin-top:18px}.d b{font-weight:850}
.sug{margin-top:16px;width:940px;border-radius:20px;background:var(--tint);padding:12px 20px}.sug .a{font-size:30px;font-weight:700;color:var(--muted)}.sug .b{font-size:41px;font-weight:850;letter-spacing:-.035em;line-height:1.3}
.src{font-size:24px;color:#7b838d;margin-top:8px;font-weight:500;letter-spacing:-.02em}
.st{display:flex;gap:20px;margin-top:34px}.st>div{width:293px;height:330px;border-radius:24px;padding-top:34px}.st .n{font-size:120px;font-weight:850;line-height:1}.st .ar{font-size:92px;line-height:1;font-weight:850}.st .t{font-size:44px;font-weight:800;margin-top:14px;letter-spacing:-.03em}.st .c{font-size:36px;font-weight:650;margin-top:4px;color:var(--muted)}
'''
FR='<svg class="card-frame" width="1080" height="1350"><rect x="35" y="35" width="1010" height="1280" rx="28" fill="none" stroke="#D0DCE5" stroke-width="2"/></svg>'
def page(n,body): (H/f'draft{n:02d}.html').write_text(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body><article class="card">{FR}{logo(n)}{body}</article></body></html>',encoding='utf8')
def radar(p,cx=604,cy=296,RR=182):
    q=lambda i,z:(cx+RR*(.2+.8*(z+2)/4)*math.cos(math.radians(-108+40*i)),cy+RR*(.2+.8*(z+2)/4)*math.sin(math.radians(-108+40*i)))
    pt=lambda zs:' '.join(f'{x:.1f},{y:.1f}' for x,y in(q(i,z) for i,z in enumerate(zs)))
    s='<svg width="940" height="590" font-family="Noto Sans KR">'
    for z in(2,1,0,-1,-2): s+=f'<polygon points="{pt([z]*9)}" fill="{"#1b5d74" if z>0 else "#1a6c80"}" fill-opacity=".20" stroke="{"#fff" if z==0 else "#7fb6c6"}" stroke-opacity="{.9 if z==0 else .35}" stroke-width="{2.5 if z==0 else 1.2}" {"stroke-dasharray=\'9 7\'" if z==0 else ""}/>'
    zs=[R[p][a] for a,_ in AX]; s+=f'<polygon points="{pt(zs)}" fill="{C[p]}" fill-opacity=".34" stroke="{C[p]}" stroke-width="5" stroke-linejoin="round"/>'
    for i,(a,l) in enumerate(AX):
        k=a in P[p][2]; x,y=q(i,zs[i]); s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{10 if k else 5}" fill="{"#fff" if k else C[p]}" stroke="{C[p]}" stroke-width="4"/>'
        t=math.radians(-108+40*i); lx,ly=cx+(RR+26)*math.cos(t),cy+(RR+(34 if abs(math.sin(t))>.8 else 26))*math.sin(t)
        an='middle' if abs(math.cos(t))<.35 else('start' if math.cos(t)>0 else 'end'); fs=(29 if a=='grf' else 32) if k else 26; L=list(l)
        if k: L[0 if a=='grf' else -1]+=' ▲' if zs[i]>0 else ' ▼'
        lh=fs*1.2; y0=ly-(len(L)-1)*lh/2+fs*.35
        if math.sin(t)<-.8: y0=ly-(len(L)-1)*lh
        if math.sin(t)>.8: y0=ly+fs*.7
        for j,w in enumerate(L): s+=f'<text x="{lx:.0f}" y="{y0+j*lh:.0f}" text-anchor="{an}" font-size="{fs}" font-weight="{850 if k else 550}" letter-spacing="-1" fill="{C[p] if k else "#b9cdd6"}">{w}</text>'
    return s+'<text x="604" y="570" text-anchor="middle" font-size="24" font-weight="500" fill="#dbe8ee">흰 점선 = 79명 평균 · 바깥으로 갈수록 높아요</text></svg>'
N={'P1':12,'P2':16,'P3':15,'P4':14,'P5':22}                      # 표 1 인원
F={'P1':2.23,'P2':2.24,'P3':2.32,'P4':2.43,'P5':2.31}            # 표 1 최대 지면반력 중앙값(체중의 배수, 계산값)
CSS+='''.fr{display:flex;gap:12px;margin-top:9px}.fr>div{width:178px;border-radius:16px;background:#f1f3f5;padding:5px 0 7px;color:#5b6570}.fr .p{font-size:26px;font-weight:750;line-height:1.2}.fr .v{font-size:40px;font-weight:850;line-height:1.12;letter-spacing:-.02em}
.cap{font-size:27px;font-weight:600;color:var(--muted);margin-top:5px;letter-spacing:-.025em}
.bub{width:850px;border-radius:30px;padding:20px 38px;font-size:46px;font-weight:600;letter-spacing:-.03em;text-align:left;line-height:1.3}.bub b{font-weight:850}
.row{display:flex;width:900px;text-align:left;padding:12px 0;border-bottom:2px solid #e3e9ee;font-size:39px;letter-spacing:-.035em;line-height:1.28;align-items:center;justify-content:flex-start}.row p{text-align:left}.row .q{width:225px;font-weight:850;color:var(--blue,#0b78d0);flex:none}.row .w{font-weight:600}
'''
for i,p in enumerate(P):
    a,b,_,d,g=P[p]
    fr=''.join(f'<div style="{"background:"+D[p]+";color:#fff" if k==p else ""}"><p class="p">{k}</p><p class="v">{v:.2f}배</p></div>' for k,v in F.items())
    page(4+i,f'<p class="tag" style="background:{D[p]}">{p} · 79명 중 {N[p]}명</p><h1 class="h2" style="font-size:58px;margin-top:6px">{a}<br><span style="color:{D[p]}">{b}</span></h1><div class="panel" style="margin-top:12px">{radar(p)}</div><p class="d" style="font-size:40px;margin-top:10px">{d}</p><div class="fr">{fr}</div><p class="cap">한 스텝의 최대 힘, 체중의 몇 배? (계산으로 추정한 중앙값)</p><div class="sug" style="margin-top:8px;padding:7px 20px"><p class="a" style="font-size:27px">연구진 제안{"" if p=="P2" else " · 효과는 아직 시험 전"}</p><p class="b" style="font-size:39px">{g}</p></div><p class="src" style="font-size:21px;margin-top:6px">Leporace et al., Sports Health 2026: 표 1, 그림 {i+1}(한글로 다시 그림, 근삿값), 부록 영상</p>')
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
from concurrent.futures import ThreadPoolExecutor
def shot(n): subprocess.run(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--virtual-time-budget=4000','--window-size=1080,1350',f'--user-data-dir={Path(sys.argv[1])/str(n)}',f'--screenshot={T}/draft/{n:02d}.png',(H/f'draft{n:02d}.html').as_uri()],capture_output=True,timeout=50)
with ThreadPoolExecutor(4) as e: list(e.map(shot,range(1,9)))
# 영상 얹기: 검은 배경은 비치게(밝은 쪽 선택), 가장자리는 흐리게
import numpy as np
from PIL import Image
VW,VH=560,700
def clip(p,w,h):
    r=subprocess.run(['ffmpeg','-v','error','-i',str(T/f'assets/video/{p.lower()}.mp4'),'-vf',f'scale={w}:{h}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    yy,xx=np.mgrid[0:h,0:w]; u=np.abs(xx/(w-1)*2-1); v=np.abs(yy/(h-1)*2-1)
    m=np.clip((1-(u**5+v**5)**.2)/.10,0,1)[...,None]
    return np.frombuffer(r,np.uint8).reshape(-1,h,w,3).astype(np.float32)*m
def video(n):
    base=np.array(Image.open(T/f'draft/{n:02d}.png').convert('RGB'))
    d=(H/f'draft{n:02d}.html').read_text(encoding='utf8'); dark=base[:,:,0].astype(int)+base[:,:,1]+base[:,:,2]<200
    top=int(np.argmax(dark[:,90:200].mean(1)>.95))   # 패널 위쪽 y
    if n==3: L=[(clip(p,272,340),70+188*k-42,top+6) for k,p in enumerate(P)]; tot=246
    else: L=[(clip(list(P)[n-4],416,520),{"P2":66,"P5":78}.get(list(P)[n-4],40),top+42)]; tot=len(L[0][0])*3
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1350','-r','30000/1001','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(T/f'draft/{n:02d}.mp4')],stdin=subprocess.PIPE)
    for t in range(tot):
        f=base.copy()
        for c,x,y in L:
            q=c[t%len(c)]; x0=max(x,72); q=q[:,x0-x:]; h,w=q.shape[:2]; r=f[y:y+h,x0:x0+w]; r[:]=np.maximum(r,q.astype(np.uint8))
        if t==0: Image.fromarray(f).save(T/f'draft/{n:02d}.png')
        ff.stdin.write(f.tobytes())
    ff.stdin.close(); ff.wait()
with ThreadPoolExecutor(3) as e: list(e.map(video,range(3,9)))
W=Image.new('RGB',(2240,1370),'gray')
for k,n in enumerate(range(1,9)): W.paste(Image.open(T/f'draft/{n:02d}.png').convert('RGB').resize((540,675)),((k%4)*560,(k//4)*690))
W.save(Path(sys.argv[1])/'d.png')
