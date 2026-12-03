"""Card images + marker rects -> assets/cards/<name>.png and cards.json {name: {marks: [[[x0,y0,x1,y1], ...], ...], rows, dark}}.
Source: Harnoor's two screenshots of LinkedIn Help "Download your data" (linkedin.com/help/linkedin/answer/a1339364,
read Nov 29 2026), in ~/Movies/FCP/img0056-rpn-graphics/src/.
- dec20: the connections-export notice, shown whole (all three bullets, every sentence complete). Harnoor's blue text
  selection is lifted off (re-composited on white) so the accent marker can wipe across the same phrase on his words:
  "email address, current company, and title of the members".
- steps: the five numbered steps, each a whole sentence; the intro sentence above them is left off so the steps read at
  ~1:1 in the top half. rows = the five step bands (card px) that reveal one by one.
Usage: <venv>/python scripts/assets.py"""
import json, os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..'); CD = f'{R}/assets/cards'
SRC = os.path.expanduser('~/Movies/FCP/img0056-rpn-graphics/src')
PAD = 36


def unselect(im, box):
    """lift a light-blue text selection: per pixel ink coverage against the selection colour, re-composited on white"""
    a = np.asarray(im).astype(np.float32); x0, y0, x1, y1 = box; r = a[y0:y1, x0:x1]
    sel = np.array([187, 214, 251], np.float32); ink = np.array([25, 25, 25], np.float32)
    k = np.clip(((sel - r) / (sel - ink)).mean(-1, keepdims=True), 0, 1)
    blue = (np.abs(r[..., :1] - r[..., 2:3]) > 25) & (r[..., 2:3] > 200)          # selection pixels only (incl. anti-aliased ink on it)
    near = (r.mean(-1, keepdims=True) < 200)
    newv = 255 * (1 - k) + ink * k
    a[y0:y1, x0:x1] = np.where(blue | ((r[..., 2:3] - r[..., :1]) > 12) & near, newv, r)
    r = a[y0:y1, x0:x1]; a[y0:y1, x0:x1] = np.where(r.min(-1, keepdims=True) > 205, 255, r)   # the selection's 1 px rim
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def pad(im):
    out = Image.new('RGB', (im.width + 2 * PAD, im.height + 2 * PAD), (255, 255, 255)); out.paste(im, (PAD, PAD)); return out


def main():
    os.makedirs(CD, exist_ok=True)
    d = Image.open(f'{SRC}/linkedin_dec20_change.png').convert('RGB').crop((0, 0, 1332, 408))      # the right edge has a black window border
    d = unselect(d, (200, 125, 1300, 210)); pad(d).save(f'{CD}/dec20.png')
    o = lambda r: [r[0] + PAD, r[1] + PAD, r[2] + PAD, r[3] + PAD]
    s = Image.open(f'{SRC}/linkedin_download_steps.png').convert('RGB').crop((50, 118, 1060, 466)); pad(s).save(f'{CD}/steps.png')
    bands = [(118, 200), (200, 268), (268, 333), (333, 398), (398, 466)]
    meta = {
        'dec20': dict(marks=[[o([211, 62, 597, 96])],                                    # "Beginning December 20th, 2026," (on the cut in: the date he misspoke)
                             [o([845, 134, 1284, 165]), o([211, 169, 451, 203])]], dark=False),   # "email address, current company, and" / "title of the members"
        'steps': dict(marks=[], rows=[[0, a - 118 + PAD, s.width + 2 * PAD, b - 118 + PAD] for a, b in bands], dark=False),
    }
    meta['steps']['rows'][0][1] = 0; meta['steps']['rows'][-1][3] = s.height + 2 * PAD
    json.dump(meta, open(f'{CD}/cards.json', 'w'), indent=1)
    for k in meta: print(k, Image.open(f'{CD}/{k}.png').size)


if __name__ == '__main__':
    main()
