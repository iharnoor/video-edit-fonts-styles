"""Screen-recording (and page-capture) inserts for the split top, pre-cut to frame folders. Each crop is in the source's raw
pixels (3420x2214 recordings), aspect 1080:960, chosen to leave out the browser's tab sidebar, the Claude app's chat history,
Raycast, the download history and the macOS "downloaded from the Internet" prompt. build.py zooms in slowly and draws marks.
Frames are written at 1296x1152 (1.2x) so the push stays sharp. Usage: <venv>/python screens.py [key ...]"""
import os, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..')
S1, S2 = f'{R}/assets/screen/scr1.mov', f'{R}/assets/screen/scr2.mov'   # 10.24.07 AM (getcraft.com + Craft Anything + PhotoCraft), 10.25.15 AM (GitHub + Claude session)
OW, OH = 1296, 1152
# key: (source, start s (video) or None (still), speed, crop x, y, w, h, seconds, tag, marks {name: (x0, y0, x1, y1) raw px})
DEFS = {
    'repo':    (S2, 8.6, 0.4, 640, 10, 2480, 2204, 5.2, 'GITHUB.COM/STORYTOLD/CRAFT-ANYTHING', {}),
    'home':    (S1, 14.4, 1.0, 920, 268, 2000, 1778, 3.0, 'GETARTCRAFT.COM · CRAFT ANYTHING', {}),
    'shape':   (S2, 150.2, 0.6, 520, 100, 2360, 2098, 8.0, 'HIS CLAUDE SESSION ON THE REPO', {}),
    'pcstart': (f'{R}/assets/screen/hi/pc_start.png', None, 1.0, 900, 300, 1900, 1689, 1.0, 'PHOTOCRAFT · HIS MAC', {}),
    'lessons': (S2, 162.8, 1.0, 440, 80, 2400, 2133, 7.0, 'HIS CLAUDE SESSION ON THE REPO', {}),
    'apps':    (f'{R}/assets/dl/apps_raw.png', None, 1.0, 0, 170, 2000, 1778, 1.0, 'GETARTCRAFT.COM/APPS · NOV 29 2026',
                {'photo': (62, 1530, 265, 1770), 'pdf': (862, 1530, 1058, 1770), 'rust': (500, 858, 775, 925)}),
    'pcthumb': (f'{R}/assets/screen/hi/pc_thumb.png', None, 1.0, 300, 0, 2400, 2133, 1.0, 'PHOTOCRAFT · HIS MAC', {}),
    'prompt':  (S2, 37.6, 1.0, 900, 200, 1600, 1422, 10.0, 'HIS CLAUDE SESSION ON THE REPO', {}),
}


def render(key):
    src, t0, sp, x, y, w, h, dur, _, _ = DEFS[key]; d = f'{R}/renders/scr/{key}'; os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(f'{d}/{f}')
    if t0 is None:
        Image.open(src).convert('RGB').crop((x, y, x + w, y + h)).resize((OW, OH), Image.LANCZOS).save(f'{d}/0000.png'); return 1
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{dur * sp:.3f}', '-i', src, '-an', '-vf',
                    f'crop={w}:{h}:{x}:{y},setpts=PTS/{sp},fps=30,scale={OW}:{OH}:flags=lanczos', f'{d}/%04d.png'], check=True)
    fs = sorted(os.listdir(d))
    for i, f in enumerate(fs): os.rename(f'{d}/{f}', f'{d}/{i:04d}.png')
    return len(fs)


if __name__ == '__main__':
    hi = f'{R}/assets/screen/hi'
    for t, nm in ((28.6, 'pc_start'), (29.8, 'pc_thumb')):
        if not os.path.exists(f'{hi}/{nm}.png'):
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(t), '-i', S1, '-frames:v', '1', f'{hi}/{nm}.png'], check=True)
    for k in (sys.argv[1:] or DEFS): print(k, render(k))
