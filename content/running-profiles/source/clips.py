"""부록 영상(youtu.be/8pgC78KPn3A)에서 P1~P5 전신 구간을 자른다. 반복 재생이 이어지게 시작과 가장 닮은 프레임에서 끝낸다.
사용: python -X utf8 source/clips.py <원본영상.mp4>"""
import subprocess, sys, numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
A=Path(__file__).resolve().parent.parent/'assets/video'
W,H=560,700
SEG={'p1':(16.2,21.6,270,215),'p2':(45.6,51.2,232,205),'p3':(79.4,85.2,280,215),'p4':(113.4,118.0,262,215),'p5':(142.6,149,212,196)}
def cut(p):
    a,b,x,y=SEG[p]
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',sys.argv[1],'-vf',f'crop={W}:{H}:{x}:{y}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    f=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3); g=f[:,::5,::5].mean(3); n=len(g)
    e,i,j=min((np.abs(g[i]-g[j]).mean()+np.abs(g[i+1]-g[j+1]).mean(),i,j) for i in range(n-82) for j in range(i+80,n-1))
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30000/1001','-i','-','-c:v','libx264','-crf','14','-pix_fmt','yuv420p',str(A/f'{p}.mp4')],input=f[i:j].tobytes(),check=True)
    return p,f'{a+i*1001/30000:.2f}~{a+j*1001/30000:.2f}초',round(e/2,1)
with ThreadPoolExecutor(3) as e:
    for r in e.map(cut,SEG): print(*r)
