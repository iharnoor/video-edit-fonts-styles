"""Stills, match-cut sheet and contact sheet from a reel's preview. Usage: <venv>/python stills.py <reel> [t ...]
- <reel>_matchcut_cuts.jpg: one row per burst cut: last frame before | first frame after | 50% overlay with the landing ring
- <reel>_contact.jpg: a frame every 2 s;  stills/: frames at the given times (always 1.0 s, the title)"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..')
REEL = sys.argv[1]; OUT = f'{R}/renders/{REEL}'; G = os.path.expanduser(f'~/Movies/FCP/software-factory-reels/{REEL}')
PV = f'{OUT}/{REEL}_preview.mp4'; RJ = json.load(open(f'{OUT}/runs.json')); os.makedirs(G, exist_ok=True)


def grab(f):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', PV, '-vf', f'select=eq(n\\,{f})', '-fps_mode', 'passthrough', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.frombytes('RGB', (1080, 1920), b)


bu = RJ['burst']; rows = []
for c in [bu['b0'] + k * bu['fpi'] for k in range(len(bu['items']) + 1)]:
    a, b = grab(c - 1), grab(c); ov = Image.blend(a, b, 0.5); d = ImageDraw.Draw(ov); x, y = bu['target']; s = bu['size'] / 2
    d.ellipse([x - s, y - s, x + s, y + s], outline=(0, 255, 120), width=4); rows.append([a, b, ov])
sh = Image.new('RGB', (3 * 270, len(rows) * 480))
for i, r in enumerate(rows):
    for j, im in enumerate(r): sh.paste(im.resize((270, 480)), (j * 270, i * 480))
for d_ in (OUT, G): sh.save(f'{d_}/{REEL}_matchcut_cuts.jpg', quality=85)
tot = RJ['total_frames']; cs = [grab(f).resize((216, 384)) for f in range(12, tot, 48)]
n = 10; ct = Image.new('RGB', (216 * n, 384 * ((len(cs) + n - 1) // n)))
for k, im in enumerate(cs): ct.paste(im, (k % n * 216, k // n * 384))
for d_ in (OUT, G): ct.save(f'{d_}/{REEL}_contact.jpg', quality=85)
os.makedirs(f'{G}/stills', exist_ok=True)
for t in [1.0] + list(map(float, sys.argv[2:])): grab(round(t * 24)).save(f'{G}/stills/{REEL}_{t:05.2f}.jpg', quality=90)
print(REEL, 'contact', len(cs), 'cut rows', len(rows))
