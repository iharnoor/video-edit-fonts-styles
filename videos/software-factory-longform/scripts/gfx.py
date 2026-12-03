"""Alpha overlays (ProRes 4444, 1920x1080, 24 fps) for their own FCPXML lanes: Chapters and Notes (name lower thirds).
Software Factories series look (img0045/img0047 high contrast): #050505 floor, pure white Pixelify Sans caps, VT323 for numbers,
one ultraviolet accent #9B4DFF, hard 8 px shadows, and the series conveyor strip (white belt, white crates, one violet crate).
Each clip: 8-frame ease in (slide + fade), 6-frame fade out. Times come from camera times through tmap."""
import json, os, subprocess, sys, importlib.util
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{R}/scripts')
from tmap import tl
spec = importlib.util.spec_from_file_location('kit', f'{R}/../img0047-rpn/scripts/kit.py'); kit = importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
text_im, shadow, INK, ACC, DIM = kit.text_im, kit.shadow, kit.INK, kit.ACC, kit.DIM
FPS = 24; W, H = 1920, 1080
G = os.path.expanduser('~/Movies/FCP/software-factory-longform/graphics'); os.makedirs(f'{G}/png', exist_ok=True)
FLOOR = (5, 5, 5, 235)

def conveyor(w):
    """series seam strip: belt with rollers and crates, one crate in the accent"""
    im = Image.new('RGBA', (w, 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 24, w, 28], fill=INK)
    for x in range(6, w, 22): d.rectangle([x, 30, x + 6, 33], fill=(120, 120, 120, 255))
    for k, x in enumerate(range(10, w - 30, 64)):
        c = ACC if k == 2 else INK
        d.rectangle([x, 4, x + 22, 22], fill=c); d.rectangle([x + 4, 8, x + 18, 18], outline=(5, 5, 5), width=2)
    return im

def chapter(n, text):
    num = text_im(f'{n:02d}', 64, (5, 5, 5), vt=True, track=2)
    tt = text_im(text, 52, INK, track=3)
    pw = 40 + 96 + 28 + tt.width + 44; ph = 112
    card = Image.new('RGBA', (pw, ph + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rectangle([0, 0, pw - 1, ph - 1], fill=FLOOR, outline=(60, 60, 60, 255), width=2)
    d.rectangle([24, 18, 24 + 96, 18 + 76], fill=ACC)
    card.alpha_composite(num, (24 + 48 - num.width // 2, 18 + 38 - num.height // 2))
    card.alpha_composite(tt, (24 + 96 + 28, ph // 2 - tt.height // 2))
    card.alpha_composite(conveyor(pw), (0, ph + 4))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.alpha_composite(shadow(card), (60, 56)); return im

def lower_third(name, role):
    nm = text_im(name, 50, INK, track=3); rl = text_im(role, 40, DIM, vt=True, track=1, upper=True)
    pw = max(nm.width, rl.width) + 96; ph = 150
    card = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rectangle([0, 0, pw - 1, ph - 1], fill=FLOOR, outline=(60, 60, 60, 255), width=2)
    d.rectangle([24, 22, 32, ph - 22], fill=ACC)
    card.alpha_composite(nm, (56, 30)); card.alpha_composite(rl, (56, 30 + nm.height + 22))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.alpha_composite(shadow(card), (60, 1000 - ph)); return im

CHAPTERS = [(27.93, 'What it is'), (61.63, "What it's not"), (195.85, 'The loop'), (261.55, 'Hype vs reality'),
            (502.89, 'Inside a factory'), (625.94, 'Two new jobs'), (670.1, 'Tokens and cost'), (919.36, 'Build yours'),
            (1065.13, 'Sandbox and /doctor'), (1245.3, 'Humans in the loop')]
NOTES = [  # (cam_from, cam_to, name, role) - names only (long-form rule: 4 notes max, wrong claims become pickups or cuts)
    (88.6, 94.0, 'ArtCraft', 'storytold/artcraft on GitHub'),
    (228.9, 234.6, 'Tereza Tížková', "Factory - AI Engineer World's Fair 2026"),
    (506.0, 511.5, 'Zach Lloyd', 'CEO, Warp'),
    (680.5, 686.3, 'Brian Armstrong', 'CEO, Coinbase'),
]

def mov(png, dur, out, fin=8, fout=6):
    n = round(dur * FPS); fo = (n - fout) / FPS
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', png, '-frames:v', str(n),
                    '-vf', f'format=rgba,fade=in:st=0:d={fin/FPS:.4f}:alpha=1,fade=out:st={fo:.4f}:d={fout/FPS:.4f}:alpha=1,format=yuva444p10le',
                    '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', out], check=True)

if __name__ == '__main__':
    items = []
    for i, (c, txt) in enumerate(CHAPTERS):
        p = f'{G}/png/chapter_{i+1:02d}.png'; chapter(i + 1, txt).save(p)
        items.append(dict(lane='Chapters', name=f'Chapter {i+1:02d} {txt}', png=p, tl=round(tl(c) * FPS) / FPS, dur=3.0, cam=c))
    for i, (a, b, nm, rl) in enumerate(NOTES):
        p = f'{G}/png/name_{i+1:02d}.png'; lower_third(nm, rl).save(p)
        s = round(tl(a) * FPS) / FPS; e = round(tl(b) * FPS) / FPS
        items.append(dict(lane='Names', name=f'Name · {nm}', png=p, tl=s, dur=round(e - s, 4), cam=a))
    for it in items:
        it['dur'] = round(it['dur'] * FPS) / FPS; it['file'] = it['png'].replace('/png/', '/').replace('.png', '.mov')
    with ThreadPoolExecutor(6) as ex: list(ex.map(lambda it: mov(it['png'], it['dur'], it['file']), items))
    json.dump(items, open(f'{R}/edit/overlays.json', 'w'), indent=1)
    for it in items: print(f"{it['lane']:9s} {it['tl']:8.2f} +{it['dur']:5.2f}  {it['name']}")
