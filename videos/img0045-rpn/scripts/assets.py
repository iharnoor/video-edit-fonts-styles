"""Card images + marker rects -> assets/cards/<name>.png and cards.json {name: {marks: [[[x0,y0,x1,y1], ...], ...], dark: bool}}
(one list of line rects per marked phrase). Marks are given in raw capture px and moved with their crop.
- anth98 / anthloop: Anthropic Engineering, "Migrating our Messages API to Rust" (anthropic.com/research/migrating-api-to-rust,
  published Nov 25, 2026), headless Chrome 1000 px x2 (assets/dl/anth_raw.png). Each card = wordmark + date, the title,
  and ONE whole paragraph (never a cut sentence).
- repo: github.com/erkamyaman/rust-anything (dark mode, 1000 px x2, assets/dl/repo_raw.png, Nov 28 2026): name row,
  the Star count chip, the About text.
Usage: <venv>/python scripts/assets.py"""
import json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..'); CD = f'{R}/assets/cards'


def compose(raw, rows, bg, pad=40, gap=26):
    """rows: list of rows; each row = list of crop boxes laid left to right. Returns image + {crop box: (dx, dy)} offsets"""
    offs, ims, y, w = {}, [], pad, 0
    for row in rows:
        x = pad; h = max(b[3] - b[1] for b in row)
        for b in row:
            offs[b] = (x - b[0], y + (h - (b[3] - b[1])) // 2 - b[1]); x += b[2] - b[0] + 60
        w = max(w, x - 60 + pad); y += h + gap
    out = Image.new('RGB', (w, y - gap + pad), bg)
    for b, (dx, dy) in offs.items(): out.paste(raw.crop(b), (b[0] + dx, b[1] + dy))
    return out, offs


def mv(rects, o): return [[r[0] + o[0], r[1] + o[1], r[2] + o[0], r[3] + o[1]] for r in rects]


def anth(name, para, marks):
    raw = Image.open(f'{R}/assets/dl/anth_raw.png').convert('RGB'); bg = raw.getpixel((30, 1000))
    WM, DATE, TITLE = (90, 40, 430, 120), (90, 1700, 330, 1815), (460, 395, 1530, 482)
    out, o = compose(raw, [[WM, DATE], [TITLE], [para]], bg)
    out.save(f'{CD}/{name}.png'); return [[r for r in mv(m, o[para])] for m in marks]


def repo():
    raw = Image.open(f'{R}/assets/dl/repo_raw.png').convert('RGB'); bg = raw.getpixel((10, 1400))
    NAME, STAR, ABOUT = (16, 330, 480, 414), (1744, 334, 1990, 410), (1490, 530, 1990, 900)
    out, o = compose(raw, [[NAME, STAR], [ABOUT]], bg)
    out.save(f'{CD}/repo.png')
    return [mv([[1752, 340, 1982, 404]], o[STAR]),                                   # "Star 11.1k"
            mv([[1500, 548, 1945, 596], [1500, 598, 1642, 646]], o[ABOUT])]          # "Rewrite your app in Rust, piece by piece"


def main():
    os.makedirs(CD, exist_ok=True)
    meta = {
        'anth98': dict(marks=anth('anth98', (380, 13700, 1620, 14160), [
            [[606, 13710, 1136, 13758]],                                              # "passed about 98% of its tests in April,"
            [[1140, 13710, 1566, 13758], [396, 13760, 1024, 13810]]]), dark=False),   # "yet only about a quarter of inputs matched on production traffic"
        'anthloop': dict(marks=anth('anthloop', (380, 3390, 1620, 3705), [
            [[506, 3500, 1566, 3550], [396, 3552, 578, 3598]],                       # "find where it differed, and automatically dispatch agents to fix those differences."
            [[1316, 3552, 1574, 3598], [396, 3602, 642, 3650]]]), dark=False),       # "uses about 70% less CPU per request"
        'repo': dict(marks=repo(), dark=True),
    }
    json.dump(meta, open(f'{CD}/cards.json', 'w'), indent=1)
    for k, v in meta.items(): print(k, Image.open(f'{CD}/{k}.png').size, len(v['marks']))


if __name__ == '__main__':
    main()
