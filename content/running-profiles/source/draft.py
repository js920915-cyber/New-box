"""러닝 프로파일 카드 10장(2026-12-31 방향: 바꿔야 할 것이 아니라 어떤 특성의 러너인가). 4~9장은 부록 영상을 얹은 MP4. 13장 버전은 draft_v13.py. 거미줄 수치는 radar.json(원문 그림 1~5를 읽은 근삿값)."""
import json, math, sys, subprocess, re
from pathlib import Path
H=Path(__file__).resolve().parent; T=H.parent; sys.path.insert(0,str(T.parents[1]/'tools/cardkit'))
from brand import logo
R=json.load(open(H/'radar.json'))
AX=[('cadence',['케이던스','Cadence']),('stance',['접지시간','Stance time']),('stiffness',['수직강성','Vertical stiffness']),('grf',['','Peak GRF']),('osc',['수직이동','Vertical oscillation']),('duty',['','Duty factor']),('vsm',['','Smoothness|(vertical)']),('apsm',['','Smoothness|(AP)']),('latsm',['','Smoothness|(lateral)'])]
C={'P1':'#4C9DFF','P2':'#35D08A','P3':'#FFD23F','P4':'#FF8A3C','P5':'#FF6FB5'}
D={'P1':'#1769D2','P2':'#12834F','P3':'#9A7400','P4':'#C9560B','P5':'#C22F7C'}
P={ # 제목(두 줄), 강조할 축, 저자의 말
'P1':('step 수가 적고,','발이 땅에 오래 머무는 러너',['cadence','stance'],'케이던스가 낮은데도<br>땅에는 더 오래 닿아요'),
'P2':('step 수가 많고, 위아래로 덜 움직이며','부드럽게 나아가는 러너',['cadence','osc'],'메트로놈처럼<br>리듬감 있는 러너예요'),
'P3':('step 수가 적고,','몸이 위아래로 출렁이는 러너',['cadence','stance','stiffness','osc'],'케이던스가 낮고,<br>충격은 중간 정도예요'),
'P4':('위로 많이 튀어 오르고,','발이 땅에 잠깐만 닿는 러너',['stance','osc'],'앞이 아니라<br>위로 달리는 것처럼 보여요'),
'P5':('step 수가 많고, 다리가','단단한 스프링처럼 버티는 러너',['cadence','stance','stiffness','osc'],'강성이 아주 높아요. 강성은<br>다리가 스프링처럼 움직이는 방식이에요')}
KO={'cadence':'케이던스','stance':'접지시간','stiffness':'수직강성','osc':'수직이동'}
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
def radar(p,cx=594,cy=286,RR=168):
    q=lambda i,z:(cx+RR*(.2+.8*(z+2)/4)*math.cos(math.radians(-108+40*i)),cy+RR*(.2+.8*(z+2)/4)*math.sin(math.radians(-108+40*i)))
    pt=lambda zs:' '.join(f'{x:.1f},{y:.1f}' for x,y in(q(i,z) for i,z in enumerate(zs)))
    s='<svg width="940" height="590" font-family="Noto Sans KR">'
    for z in(2,1,0,-1,-2): s+=f'<polygon points="{pt([z]*9)}" fill="{"#1b5d74" if z>0 else "#1a6c80"}" fill-opacity=".20" stroke="{"#fff" if z==0 else "#7fb6c6"}" stroke-opacity="{.9 if z==0 else .35}" stroke-width="{2.5 if z==0 else 1.2}" {"stroke-dasharray=\'9 7\'" if z==0 else ""}/>'
    zs=[R[p][a] for a,_ in AX]; s+=f'<polygon points="{pt(zs)}" fill="{C[p]}" fill-opacity=".34" stroke="{C[p]}" stroke-width="5" stroke-linejoin="round"/>'
    for i,(a,l) in enumerate(AX):
        k=a in P[p][2]; x,y=q(i,zs[i]); s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{10 if k else 5}" fill="{"#fff" if k else C[p]}" stroke="{C[p]}" stroke-width="4"/>'
        t=math.radians(-108+40*i); lx,ly=cx+(RR+26)*math.cos(t),cy+(RR+(34 if abs(math.sin(t))>.8 else 26))*math.sin(t)
        an='middle' if abs(math.cos(t))<.35 else('start' if math.cos(t)>0 else 'end'); ko,en=l
        if ko and k: ko+=' ▲' if zs[i]>0 else ' ▼'
        rows=([(ko,33 if k else 27,850 if k else 650,C[p] if k else '#c9dbe4')] if ko else [])+[(w,21,500,'#dbe8ee' if k else '#9fb6c1') for w in en.split('|')]
        hh=sum(f*1.15 for _,f,_,_ in rows); y=ly-hh/2
        if math.sin(t)<-.8: y=ly-hh+8
        if math.sin(t)>.8: y=ly-4
        for w,f,wt,c in rows: s+=f'<text x="{lx:.0f}" y="{y+f*.92:.0f}" text-anchor="{an}" font-size="{f}" font-weight="{wt}" letter-spacing="-.6" fill="{c}">{w}</text>'; y+=f*1.15
    return s+'<text x="594" y="566" text-anchor="middle" font-size="23" font-weight="500" fill="#dbe8ee">흰 점선 = 79명 평균 · 바깥으로 갈수록 높아요</text></svg>'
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
CSS+='''.ch{display:flex;gap:12px;justify-content:center;margin-top:16px}.ch>div{border-radius:18px;padding:6px 22px 8px;background:#f1f3f5}.ch>.up{color:#fff}.ch p{font-size:38px;font-weight:800;letter-spacing:-.035em;line-height:1.3}
.qt{width:940px;margin-top:20px;background:var(--tint);border-radius:22px;padding:16px 20px 20px}.ql{font-size:30px;font-weight:800;letter-spacing:-.025em;line-height:1.25}.qq{font-size:46px;font-weight:850;letter-spacing:-.035em;line-height:1.27;margin-top:4px}
.gl{width:940px;border-radius:22px;background:var(--tint);padding:14px 30px 16px;margin-top:20px}.gl .g{display:flex}.gl p{text-align:left;font-size:35px;letter-spacing:-.03em;line-height:1.45}.gl .k{width:180px;font-weight:850;color:#0b78d0}.gl .v{font-weight:650}
.ph{overflow:hidden;position:relative;border-radius:24px;flex:none}.ph img{position:absolute}
'''
for i,p in enumerate(P):
    a,b,ks,q=P[p]
    chips=''.join(f'<div class="{"up" if R[p][k]>0 else ""}" style="{"background:"+D[p] if R[p][k]>0 else "color:#5b6570"}"><p>{KO[k]} {"↑" if R[p][k]>0 else "↓"}</p></div>' for k in KO if k in ks)
    page(4+i,f'''<p class="tag" style="background:{D[p]};margin-top:-10px">{p} · 79명 중 {N[p]}명</p><h1 class="h2" style="font-size:62px;margin-top:8px">{a}<br><span style="color:{D[p]}">{b}</span></h1><div class="ch">{chips}</div>
<div class="panel" style="margin-top:18px">{radar(p)}</div>
<div class="qt"><p class="ql" style="color:{D[p]}">논문 저자의 말</p><p class="qq"{' style="font-size:40px"' if p=="P5" else ""}>“{q}”</p></div>
<p class="src" style="font-size:20px;margin-top:12px">↑↓ 79명 평균과 비교 · Leporace et al., Sports Health 2026: 그림 {i+1}, 부록 영상 · 저자 인터뷰(의역)</p>''')
page(1,'''<div style="height:14px"></div><h1 class="h2" style="font-size:92px;line-height:1.16">같은 속도인데,<br><span class="accent">왜 달리는 모습은 다를까?</span></h1><p class="d" style="font-size:44px;margin-top:20px">러너 79명의 달리기를 들여다본 연구</p>
<div style="margin-top:34px;width:930px;height:720px;border-radius:14px;overflow:hidden;box-shadow:0 18px 50px rgba(15,35,55,.26),0 0 0 1.5px #d5dde4;position:relative;background:#fff"><img src="../assets/paper/cover.png" style="width:930px;display:block"></div>
<p class="src" style="margin-top:20px">Leporace et al., Sports Health 2026;18(1):222-229</p>''')
page(2,'''<div style="height:34px"></div><h1 class="h2" style="font-size:80px">같은 움직임을 봤는데<br><span class="accent">연구마다 말이 달라요</span></h1>
<p class="d" style="margin-top:28px"><b>장경인대증후군(무릎 바깥쪽 통증)</b>을 겪은 러너는<br>달릴 때 허벅지가 안쪽으로 더 모일까?</p>
<div class="bub" style="background:#fdeeee;margin:34px 60px 0 0">어떤 연구는 “네, <b class="warn">더 모여요</b>”</div>
<div class="bub" style="background:#eaf4fd;margin:20px 0 0 60px">다른 연구는 “아니요, 오히려 <b class="accent">덜 모여요</b>”</div>
<div class="bub" style="background:#f1f3f5;margin:20px 60px 0 0">또 다른 연구는 “<b>차이를 못 찾았어요</b>”</div>
<p class="key" style="margin-top:46px;line-height:1.35">그래서 <span class="accent">움직임 하나만</span> 보고<br>좋다, 나쁘다 말하기 어려워요</p>
<p class="src" style="margin-top:24px">Willwacher et al., Sports Med 2022 (체계적 고찰)</p>''')
g=lambda k,v:f'<div class="g"><p class="k">{k}</p><p class="v">{v}</p></div>'
page(3,f'''<h1 class="h2" style="font-size:68px;margin-top:0">그래서 이번엔<br><span class="accent">움직임 9가지를 한꺼번에</span> 봤어요</h1>
<div class="ph" style="width:940px;height:250px;margin-top:20px"><img src="../assets/photos/shoe_both_low.jpg" style="left:0;top:-58px;width:940px"></div>
<div style="margin-top:8px"><div class="row"><p class="q">누구를?</p><p class="w">취미로 달리는 러너 <b>79명</b></p></div><div class="row"><p class="q">몸 상태는?</p><p class="w">최근 1년, 러닝으로 다리가 아파<br><b>일주일 이상 쉬거나 줄인 적 없음</b></p></div><div class="row" style="border:0"><p class="q">어떻게?</p><p class="w"><b>같은 속도</b>로 달리며 3차원 동작 분석</p></div></div>
<div class="gl">{g("케이던스","1분 동안의 step 수")}{g("접지시간","발이 땅에 닿아 있는 시간")}{g("수직강성","땅을 디딜 때 다리가 버티는 정도")}{g("수직이동","몸이 위아래로 움직이는 폭")}</div>
<p class="key" style="margin-top:22px;font-size:52px">달리는 특성이 <span class="accent">다섯 가지</span>로 나뉘었어요</p>
<p class="src" style="margin-top:6px">Leporace et al., Sports Health 2026 · 사진: AI 생성</p>''')
lab=''.join(f'<div style="position:absolute;left:{188*k}px;width:188px;bottom:14px;text-align:center;color:#fff"><p style="font-size:38px;font-weight:850;color:{C[p]};line-height:1.15">{p}</p><p style="font-size:29px;font-weight:650;line-height:1.2">{N[p]}명</p></div>' for k,p in enumerate(P))
page(9,f'''<div style="height:30px"></div><p class="d" style="font-size:46px;font-weight:800;color:#5b6570">논문 저자의 말</p><h1 class="h2" style="font-size:96px;margin-top:10px">“틀린 달리기는<br><span class="accent">없어요</span>”</h1>
<div class="panel" style="height:440px;margin-top:40px">{lab}</div>
<p class="d" style="font-size:47px;margin-top:40px;line-height:1.4">최근 1년, 아파서 오래 쉬거나 줄인 적 없는<br>러너들도 달리는 특성은 <b>다섯 가지</b>로 달랐어요</p>
<p class="src" style="margin-top:20px">Leporace et al., Sports Health 2026: 부록 영상 · 저자 인터뷰</p>''')
page(10,'''<div style="height:6px"></div><h1 class="h2" style="font-size:76px">달리기 분석은<br><span class="accent">잘 뛰나 못 뛰나</span>가 아니에요</h1>
<div style="display:flex;gap:16px;margin-top:34px"><div class="ph" style="width:462px;height:500px"><img src="../assets/photos/shoe_pro4_run.jpg" style="left:-98px;top:0;width:750px"></div><div class="ph" style="width:462px;height:500px"><img src="../assets/photos/shoe_alpha_run.jpg" style="left:-20px;top:0;width:750px"></div></div>
<div class="qt" style="margin-top:28px"><p class="ql" style="color:#0b78d0">논문 저자의 말</p><p class="qq">“내 몸이 어떤 부담을 다루고 있는지<br>알아보는 거예요”</p></div>
<p class="key warn" style="margin-top:30px;font-size:60px">아프지 말고 재밌게 뛰세요 ♥</p><p class="src" style="margin-top:12px">저자 인터뷰(의역) · 사진: AI 생성, 신발 광고 아님</p>''')
from concurrent.futures import ThreadPoolExecutor
def shot(n): subprocess.run(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--virtual-time-budget=4000','--window-size=1080,1350',f'--user-data-dir={Path(sys.argv[1])/str(n)}',f'--screenshot={T}/draft/{n:02d}.png',(H/f'draft{n:02d}.html').as_uri()],capture_output=True,timeout=50)
with ThreadPoolExecutor(4) as e: ONLY=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 and sys.argv[2][0].isdigit() else list(range(1,11)); list(e.map(shot,ONLY))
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
    if n==9: L=[(clip(p,272,340),70+188*k-42,top+6) for k,p in enumerate(P)]; tot=246
    else: L=[(clip(list(P)[n-4],416,520),{"P2":66,"P5":78}.get(list(P)[n-4],40),top+40)]; tot=len(L[0][0])*3
    # PPTX에 넣을 조각 영상
    X0=min(max(x,72) for c,x,y in L); Y0=min(y for c,x,y in L); X1=min(1008,max(x+c.shape[2] for c,x,y in L)); Y1=max(y+c.shape[1] for c,x,y in L); X0,Y0,X1=(80,Y0+4,1000) if n==9 else(X0,Y0,X1); X1-=(X1-X0)%2; Y1-=(Y1-Y0)%2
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
with ThreadPoolExecutor(3) as e: list(e.map(video,[n for n in range(4,10) if n in ONLY]))
W=Image.new('RGB',(5*740,2*925),'gray')
for n in range(1,11): W.paste(Image.open(T/f'draft/{n:02d}.png').convert('RGB').resize((730,912)),((n-1)%5*740,(n-1)//5*925))
W.crop((0,0,2220,925)).save(Path(sys.argv[1])/'a.png'); W.crop((2220,0,3700,925)).save(Path(sys.argv[1])/'b.png'); W.crop((0,925,3700,1850)).save(Path(sys.argv[1])/'c.png')
