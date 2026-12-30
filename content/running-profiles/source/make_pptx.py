"""draft.py가 만든 source/draftNN.html을 편집 가능한 PPTX로 바꾼다. 글자=글상자(한 줄 하나), 도표·화살표·퍼즐=도형, 사진=자르기 조절되는 그림, 뼈대=영상 개체.
실행: python -X utf8 source/make_pptx.py <임시 폴더>   (먼저 draft.py 실행)"""
import sys, json, re, io, html, subprocess, base64
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
from lxml import etree
from pptx import Presentation
from pptx.util import Emu
from pptx.oxml import parse_xml
H=Path(__file__).resolve().parent; T=H.parent; TMP=Path(sys.argv[1]); PX=9525
JS=(H/'pptx_layers.js').read_text(encoding='utf8')
NS='xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
def grab(n):
    f=H/f'_lay{n:02d}.html'; f.write_text((H/f'draft{n:02d}.html').read_text(encoding='utf8').replace('</body>',f'<script>{JS}</script></body>'),encoding='utf8')
    try:
        for _ in range(4):
            r=subprocess.run(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--allow-file-access-from-files','--virtual-time-budget=4000','--window-size=1080,1350',f'--user-data-dir={TMP/("L%d"%n)}','--dump-dom',f.as_uri()],capture_output=True,timeout=50).stdout.decode('utf8')
            m=re.search(r'<pre id="out">(.*?)</pre>',r,re.S)
            if m: return json.loads(html.unescape(m[1]))
        raise SystemExit(f'{n}장 좌표를 못 읽음')
    finally: f.unlink()
e=lambda v:int(round(v*PX))
def solid(c,a=1): return f'<a:solidFill><a:srgbClr val="{c[1:].upper()}">'+(f'<a:alpha val="{round(a*100000)}"/>' if a<1 else '')+'</a:srgbClr></a:solidFill>'
def ln(o):
    if not o.get('line'): return '<a:ln><a:noFill/></a:ln>'
    c,a,w=o['line']; return f'<a:ln w="{e(w)}">{solid(c,a)}'+('<a:prstDash val="dash"/>' if o.get('dash') else '')+'<a:round/>'+('<a:tailEnd type="triangle" w="med" len="med"/>' if o.get('arrow') else '')+'</a:ln>'
def rr(w,h,r): return f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {round(min(r/min(w,h),.5)*100000)}"/></a:avLst></a:prstGeom>' if r else '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
def sp(i,name,x,y,w,h,geom,fill,line):
    return f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{i}" name="{html.escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm>{geom}{fill}{line}</p:spPr><p:txBody><a:bodyPr anchor="ctr"/><a:lstStyle/><a:p><a:endParaRPr lang="ko-KR"/></a:p></p:txBody></p:sp>'
def path(i,name,o):
    tk=re.findall(r'[MLCZ]|-?[\d.]+',o['d']); seg=[];k=0;cmd=''
    while k<len(tk):
        if tk[k].isalpha(): cmd=tk[k];k+=1
        if cmd=='Z': seg.append(('Z',[]));continue
        n=6 if cmd=='C' else 2; v=[float(z) for z in tk[k:k+n]];k+=n; seg.append((cmd,[(v[j]+o['ox'],v[j+1]+o['oy']) for j in range(0,n,2)]))
    P=[q for _,s in seg for q in s]; x0=min(q[0] for q in P);y0=min(q[1] for q in P);w=max(q[0] for q in P)-x0;h=max(q[1] for q in P)-y0
    tag={'M':'moveTo','L':'lnTo','C':'cubicBezTo'}
    s=''.join('<a:close/>' if c=='Z' else f'<a:{tag[c]}>'+''.join(f'<a:pt x="{e(a-x0)}" y="{e(b-y0)}"/>' for a,b in q)+f'</a:{tag[c]}>' for c,q in seg)
    g=f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{e(w)}" h="{e(h)}"{"" if o["fill"] else " fill=\"none\""}>{s}</a:path></a:pathLst></a:custGeom>'
    return sp(i,name,x0,y0,w,h,g,solid(*o['fill']) if o['fill'] else '<a:noFill/>',ln(o))
def text(i,o):
    def rpr(s,t='a:rPr'):
        f=f"RCardnews W{min((500,650,700,750,800,850),key=lambda v:abs(v-s['weight']))}"
        return f'<{t} lang="ko-KR" altLang="en-US" sz="{round(s["size"]*75)}" b="0" spc="{round(s["spacing"]*75)}" kern="0" dirty="0">{solid(s["color"])}<a:latin typeface="{f}"/><a:ea typeface="{f}"/><a:cs typeface="{f}"/></{t}>'
    L,R=o['l'],o['r']; al=o['al']; al='left' if al=='start' else al
    if al=='left': x,w=L,R-L+60
    elif al=='right': x,w=L-60,R-L+60
    else: x,w=L-60,R-L+120
    x2=min(x+w,1060); x=max(x,20); 
    if al=='center': m=(L+R)/2; hw=min(m-x,x2-m); x,x2=m-hw,m+hw
    y=o['top']+.06*max(r['s']['size'] for r in o['runs']); lab=''.join(r['x'] for r in o['runs'])
    return f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{i}" name="{html.escape("글자: "+lab[:24])}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(x2-x)}" cy="{e(o["bot"]-o["top"])}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr><p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"><a:noAutofit/></a:bodyPr><a:lstStyle/><a:p><a:pPr algn="{dict(left="l",right="r").get(al,"ctr")}"><a:lnSpc><a:spcPct val="100000"/></a:lnSpc><a:spcBef><a:spcPts val="0"/></a:spcBef><a:buNone/></a:pPr>'+''.join(f'<a:r>{rpr(r["s"])}<a:t>{html.escape(r["x"],quote=False)}</a:t></a:r>' for r in o['runs'])+rpr(o['runs'][-1]['s'],'a:endParaRPr')+'</a:p></p:txBody></p:sp>'
def pic(o):
    if o['src'].startswith('data:'): return io.BytesIO(base64.b64decode(o['src'].split(',')[1]))
    im=Image.open((H/o['src']).resolve()).convert('RGB'); b=io.BytesIO()
    if o['blend']:   # 어두운 배경은 투명하게: 패널 색보다 밝은 만큼만 보이게
        a=np.array(im).astype(np.float32); bg=np.array([0x10,0x23,0x2f],np.float32); m=np.maximum(a,bg); al=np.clip((m-bg).max(2)/22,0,1)[...,None]
        c=np.clip((m-bg*(1-al))/np.maximum(al,1e-3),0,255); Image.fromarray(np.concatenate([c,al*255],2).astype(np.uint8),'RGBA').save(b,'PNG')
    elif o['src'].endswith('.png'): im.save(b,'PNG')
    else: im.save(b,'JPEG',quality=93)
    b.seek(0); return b
TIMING='''<p:timing %s><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="5" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="afterEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="6" dur="%d" fill="hold"/><p:tgtEl><p:spTgt spid="%d"/></p:tgtEl></p:cBhvr></p:cmd></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq><p:video><p:cMediaNode mute="1"><p:cTn id="7" repeatCount="indefinite" fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="%d"/></p:tgtEl></p:cMediaNode></p:video></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'''
with ThreadPoolExecutor(4) as ex: cards=list(ex.map(grab,range(1,14)))
pr=Presentation(); pr.slide_width=Emu(1080*PX); pr.slide_height=Emu(1350*PX)
bg=Image.new('RGB',(2160,2700),'white'); ImageDraw.Draw(bg).rounded_rectangle((68,68,2092,2632),58,outline='#D0DCE5',width=4); bb=io.BytesIO(); bg.save(bb,'PNG')
for n,els in enumerate(cards,1):
    s=pr.slides.add_slide(pr.slide_layouts[6]); tree=s.shapes._spTree; nid=[10]
    bb.seek(0); _,rid=s.part.get_or_add_image_part(bb)
    s._element.cSld.insert(0,parse_xml(f'<p:bg {NS}><p:bgPr><a:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></a:blipFill><a:effectLst/></p:bgPr></p:bg>'))
    def new(): nid[0]+=1; return nid[0]
    def add(x): tree.append(parse_xml(x))
    def movie():
        x,y,w,h=json.loads((T/f'assets/video/card{n:02d}.json').read_text()); f=T/f'assets/video/card{n:02d}.mp4'
        m=s.shapes.add_movie(str(f),e(x),e(y),e(w),e(h),poster_frame_image=str(f.with_suffix('.png')),mime_type='video/mp4'); m._element.nvPicPr.cNvPr.set('id',str(new())); m.name='뼈대 영상'
        d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)],capture_output=True,text=True).stdout)
        for t in s._element.findall('{http://schemas.openxmlformats.org/presentationml/2006/main}timing'): s._element.remove(t)
        i=m.shape_id; s._element.append(parse_xml(TIMING%(NS,round(d*1000),i,i)))
    pn=0
    for o in els:
        t=o['t']
        if t=='box':
            add(sp(new(),'패널 배경' if o.get('panel') else '박스' if o['h']>4 else '구분선',o['x'],o['y'],o['w'],o['h'],rr(o['w'],o['h'],o['rad']),solid(o['fill']),'<a:ln><a:noFill/></a:ln>'))
            if o.get('panel') and 3<=n<=9: movie()
        elif t=='img':
            b,c=o['b'],o['c']; x0,y0=max(b['x'],c['x']),max(b['y'],c['y']); x1,y1=min(b['x']+b['w'],c['x']+c['w']),min(b['y']+b['h'],c['y']+c['h'])
            q=s.shapes.add_picture(pic(o),e(x0),e(y0),e(x1-x0),e(y1-y0)); q._element.nvPicPr.cNvPr.set('id',str(new())); q.name='로고' if o['logo'] else '사진'
            q.crop_left=(x0-b['x'])/b['w'];q.crop_right=(b['x']+b['w']-x1)/b['w'];q.crop_top=(y0-b['y'])/b['h'];q.crop_bottom=(b['y']+b['h']-y1)/b['h']
            if o['rad'] and not o['blend']:
                g=q._element.spPr.find('{http://schemas.openxmlformats.org/drawingml/2006/main}prstGeom'); g.getparent().replace(g,parse_xml(rr(x1-x0,y1-y0,o['rad']).replace('<a:prstGeom','<a:prstGeom '+NS,1)))
            if n==1 and not o['logo']: q._element.spPr.append(parse_xml(f'<a:ln {NS} w="14288">{solid("#d5dde4")}</a:ln>')); q._element.spPr.append(parse_xml(f'<a:effectLst {NS}><a:outerShdw blurRad="{e(50)}" dist="{e(18)}" dir="5400000" algn="ctr" rotWithShape="0"><a:srgbClr val="0F2337"><a:alpha val="26000"/></a:srgbClr></a:outerShdw></a:effectLst>'))
        elif t=='circle': add(sp(new(),'표시 원' if n>9 else '도표 점',o['ox']+o['cx']-o['rr'],o['oy']+o['cy']-o['rr'],2*o['rr'],2*o['rr'],'<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>',solid(*o['fill']),ln(o)))
        elif t=='path': pn+=1; add(path(new(),'화살표' if o['arrow'] else f'퍼즐 조각 {pn}' if n==13 else '도표 값' if pn==6 else '도표 바탕',o))
        elif t=='text': add(text(new(),o))
pr.core_properties.title='러닝 프로파일 5가지'; pr.core_properties.author='R스포츠재활센터'
pr.save(T/'draft/running-profiles.pptx'); print('저장',sum(len(c) for c in cards))
