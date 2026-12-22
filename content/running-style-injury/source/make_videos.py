"""3·7장 영상 카드(MP4): 렌더한 카드 PNG 위 사진 자리에 영상을 얹는다. 자리는 layers.json에서 읽는다."""
import json, subprocess
from pathlib import Path
R = Path(__file__).resolve().parent.parent
L = json.loads((R / 'adobe-express/build/layers.json').read_text(encoding='utf-8-sig'))
def cards(x):
    return x if isinstance(x, list) else x.get('cards') or list(x.values())
for n, alt, clip in ((3, '옆으로', 'crowd'), (7, '달리는 다리', 'legs')):
    sh = next(s for s in cards(L)[n - 1]['shapes'] if str(s.get('alt', '')).startswith(alt))
    b = sh.get('clip') or sh; x, y, w, h = (round(b[k]) for k in 'xywh')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', R / f'exports/{n:02d}.png', '-i', R / f'assets/video/{clip}.mp4', '-filter_complex',
                    f'[1:v]scale={w}:{h}[v];[0:v][v]overlay={x}:{y}:shortest=1,format=yuv420p', '-r', '30', '-c:v', 'libx264', '-crf', '18', '-movflags', '+faststart', R / f'delivery/{n:02d}.mp4'], check=True)
    print(n, x, y, w, h)
