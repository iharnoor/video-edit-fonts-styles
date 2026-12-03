"""Privacy blur: hides a teammate's name, the work repo/org name and the chat title wherever they appear in the screen footage used
in the edit. Text found by Apple Vision OCR (scripts/ocr.swift) on 2 fps samples of the punched-in screen (edit/priv/sXXX_NNNN.jpg,
output 1920x1080 space). Each box is padded 18 px; the mask is the union of every box found in the same shot (segments split where the samples jump).
One full-frame ProRes 4444 clip per affected screen segment: the same crop, heavily blurred, alpha = the boxes. Lane "Privacy"."""
import json, os, re, subprocess, collections
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.expanduser('~/Movies/FCP/software-factory-longform/graphics/privacy'); os.makedirs(G, exist_ok=True)
PAT = re.compile(r'maxinne|axinne|assembly|events.?cal|devrel|relcal|marketing|quicklink|/users/|events-a|vercel\.app', re.I)
SG = json.load(open(f'{R}/edit/segments.json'))
hits = collections.defaultdict(list)
for ln in open(f'{R}/edit/priv_hits.tsv'):
    p, txt, box = ln.rstrip('\n').split('\t')
    if not PAT.search(txt): continue
    m = re.search(r's(\d{3})_(\d{4})\.jpg', p); x, y, w, h = map(int, box.split())
    hits[int(m.group(1))].append((int(m.group(2)), (x - 18, y - 18, x + w + 18, y + h + 18), txt))
items = []
def build(i):
    s = SG[i]; n = max(1, -(-s['dur'] // 12))          # 2 fps samples
    by = collections.defaultdict(list)
    for k, b, _ in hits[i]: by[k].append(b)
    still = s['mode'] == 'still'
    md = f'{G}/m{i:03d}'; os.makedirs(md, exist_ok=True)
    # split the segment into shots (a jump in the 2 fps samples), then union the boxes inside each shot: text that scrolls
    # or reflows stays covered, and boxes never spill onto the next shot
    import numpy as np
    sm = lambda k: np.asarray(Image.open(f'{R}/edit/priv/s{i:03d}_{k:04d}.jpg').convert('L').resize((96, 54)), np.float32) if os.path.exists(f'{R}/edit/priv/s{i:03d}_{k:04d}.jpg') else None
    shot, cur, prev = [], 0, None
    for k in range(n):
        a = sm(k)
        if prev is not None and a is not None and np.abs(a - prev).mean() > 18: cur += 1
        if a is not None: prev = a
        shot.append(cur)
    for k in range(n):
        m = Image.new('L', (1920, 1080), 0); d = ImageDraw.Draw(m)
        for kk, bs in by.items():
            if still or shot[min(kk, n - 1)] in {shot[max(0, k - 1)], shot[k], shot[min(n - 1, k + 1)]}:   # ±0.5 s across a cut
                for b in bs: d.rounded_rectangle(b, 10, fill=255)
        m.save(f'{md}/{k:04d}.png')
    out = f'{G}/blur_{i:03d}.mov'
    if still: src = ['-loop', '1', '-framerate', '24', '-i', s['file'].replace('.mov', '.png')]
    else:
        x, y, w = s['crop']; hh = round(w * 9 / 16)
        src = ['-ss', f"{s['scr_in_s']:.4f}", '-t', f"{s['dur'] / 24 + 0.3:.4f}", '-i', f'{R}/assets/screen.mov']
    crop = '' if still else f'crop={w}:{hh}:{x}:{y},scale=1920:1080,'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *src, '-framerate', '2', '-i', f'{md}/%04d.png', '-filter_complex',
                    f'[0:v]{crop}fps=24,setpts=PTS-STARTPTS,boxblur=28:3,format=rgba[b];[1:v]fps=24,setpts=PTS-STARTPTS,format=gray[m];[b][m]alphamerge,format=yuva444p10le[o]',
                    '-map', '[o]', '-frames:v', str(s['dur']), '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', out], check=True)
    return dict(seg=i, tl=s['tl'], dur=s['dur'], file=out, tag=s['tag'], texts=sorted({t for _, _, t in hits[i]}))
with ThreadPoolExecutor(6) as ex: items = list(ex.map(build, sorted(hits)))
json.dump(items, open(f'{R}/edit/privacy.json', 'w'), indent=1)
for it in items: print(it['seg'], round(it['tl'] / 24, 1), round(it['dur'] / 24, 1), it['tag'], it['texts'][:3])
