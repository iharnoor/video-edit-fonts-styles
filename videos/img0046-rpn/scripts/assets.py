"""Card images + marker rects -> assets/cards/<name>.png and cards.json {name: {marks: [[[x0,y0,x1,y1], ...], ...], dark: bool}}
(one list of line rects per marked phrase). Marks are given in raw capture px and moved with their crop.
- agentsmd: agents.md home page (the open AGENTS.md format, "a README for agents"), headless Chrome 1000 px x2, Nov 28 2026
  (assets/dl/agentsmd_raw.png): title, tagline and the "README for agents ... instructions" paragraph, whole.
- ibm_head / clay_1859: reused from videos/img1769-rpn (IBM Think, Nov 20 2026, "Anthropic mathematician claims AI helped
  solve a 167-year-old math mystery"; claymath.org/millennium-problems, captured Nov 22 2026).
Usage: <venv>/python scripts/assets.py"""
import json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..'); CD = f'{R}/assets/cards'


def mv(rects, o): return [[r[0] + o[0], r[1] + o[1], r[2] + o[0], r[3] + o[1]] for r in rects]


def agentsmd():
    raw = Image.open(f'{R}/assets/dl/agentsmd_raw.png').convert('RGB'); C = (20, 150, 1420, 610)
    pad = 40; bg = raw.getpixel((10, 10)); out = Image.new('RGB', (C[2] - C[0] + 2 * pad, C[3] - C[1] + 2 * pad), bg)
    out.paste(raw.crop(C), (pad, pad)); out.save(f'{CD}/agentsmd.png'); o = (pad - C[0], pad - C[1])
    return [mv([[474, 446, 822, 490]], o),                                   # "README for agents"
            mv([[236, 502, 644, 548]], o)]                                    # "context and instructions"


def main():
    os.makedirs(CD, exist_ok=True)
    meta = {
        'agentsmd': dict(marks=agentsmd(), dark=True),
        'ibm_head': dict(marks=[[[962, 222, 1790, 312]], [[20, 322, 1030, 412]]], dark=False),   # "claims AI helped solve" / "167-year-old math mystery"
        'clay_1859': dict(marks=[[[330, 22, 960, 72], [28, 82, 214, 128]]], dark=False),       # "one of the seven Millennium Prize Problems"
    }
    json.dump(meta, open(f'{CD}/cards.json', 'w'), indent=1)
    for k, v in meta.items(): print(k, Image.open(f'{CD}/{k}.png').size, len(v['marks']))


if __name__ == '__main__':
    main()
