"""Held screen frames (where the live screen showed a chat sidebar, a desktop swipe or a black app switch): one ProRes 422 HQ
1920x1080 clip per 'still' segment, cropped exactly like the live screen. graphics/stills/st_XXX.mov; writes 'file' into segments.json."""
import json, os, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.expanduser('~/Movies/FCP/software-factory-longform/graphics/stills'); os.makedirs(G, exist_ok=True)
SG = json.load(open(f'{R}/edit/segments.json'))
for i, s in enumerate(SG):
    if s['mode'] != 'still': continue
    x, y, w = s['crop']; h = round(w * 9 / 16); out = f'{G}/st_{i:03d}.mov'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{s['still_src']:.4f}", '-i', f'{R}/assets/screen.mov', '-frames:v', '1', '-vf',
                    f'crop={w}:{h}:{x}:{y},scale=1920:1080:flags=lanczos', f'{G}/st_{i:03d}.png'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '24', '-i', f'{G}/st_{i:03d}.png', '-frames:v', str(s['dur']),
                    '-pix_fmt', 'yuv422p10le', '-c:v', 'prores_ks', '-profile:v', '3', out], check=True)
    s['file'] = out; print(i, s['tag'], s['dur'] / 24)
json.dump(SG, open(f'{R}/edit/segments.json', 'w'), indent=1)
