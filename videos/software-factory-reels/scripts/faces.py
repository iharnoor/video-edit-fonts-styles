"""Apple Vision face box per camera piece (frame at the piece's 1/3 and 2/3, median). Writes edit/<reel>/faces.json."""
import json, os, subprocess, sys, statistics
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..'); sys.path.insert(0, HERE)
from cut import SRC
FA = os.path.expanduser('~/.cache/fast-rpn/faces_all')
for reel in sys.argv[1:]:
    P = json.load(open(f'{R}/edit/{reel}/pieces.json')); out = []
    for k, p in enumerate(P):
        if p['src'] != 'cam': out.append(None); continue
        fs = []
        for j, q in enumerate((0.33, 0.67)):
            t = p['in'] + (p['out'] - p['in']) * q; fn = f'{R}/edit/fr/c_{t:.2f}.jpg'
            if not os.path.exists(fn): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', SRC['cam'], '-frames:v', '1', '-q:v', '3', fn], check=True)
            fs.append(fn)
        r = subprocess.run([FA, *fs], capture_output=True, text=True).stdout.strip().splitlines()
        boxes = []
        for line in r:
            for seg in line.split('.jpg', 1)[-1].split(';'):        # path has spaces: parse after '.jpg'; keep the biggest face
                parts = seg.split()
                if len(parts) == 4: boxes.append(list(map(float, parts)))
        assert boxes, (reel, k, r)
        boxes = sorted(boxes, key=lambda b: -b[2])[:2]
        m = [statistics.median(b[i] for b in boxes) for i in range(4)]
        out.append(dict(x=m[0], y=m[1], w=m[2], h=m[3]))
    json.dump(out, open(f'{R}/edit/{reel}/faces.json', 'w'), indent=1)
    print(reel, [None if f is None else (round(f['x']), round(f['y']), round(f['w'])) for f in out])

# one shared transform for every split clip of a reel (Harnoor's IMG_0045 pass): split pieces get the reel's median box
import cut as _c
for reel in sys.argv[1:]:
    P = json.load(open(f'{R}/edit/{reel}/pieces.json')); F = json.load(open(f'{R}/edit/{reel}/faces.json'))
    sp = [F[k] for k, p in enumerate(P) if p['mode'] == 'split']
    if sp:
        m = {key: statistics.median(f[key] for f in sp) for key in 'xywh'}
        F = [dict(m) if p['mode'] == 'split' else F[k] for k, p in enumerate(P)]
        json.dump(F, open(f'{R}/edit/{reel}/faces.json', 'w'), indent=1); print(reel, 'shared split box', {k: round(v) for k, v in m.items()})
