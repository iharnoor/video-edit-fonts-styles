"""Card images + marker rects -> assets/cards/<name>.png and cards.json {name: {marks: [[[x0,y0,x1,y1], ...], ...], dark: bool}}
(one list of line rects per marked phrase). Marks are given in raw capture px and moved with their crop.
- agents: agents.md home page (headless Chrome 1000 px x2, assets/dl/agents_raw.png, Nov 28 2026): title, tagline, the
  "README for agents" paragraph and the sample AGENTS.md file, whole.
- note: Levent Alpoge's note on the Riemann Hypothesis (alpo.ge/remark.pdf, copied from img1769-rpn, downloaded Nov 22 2026),
  page 1 paragraph via pymupdf at 4x; marks from its text layer.
Usage: <venv>/python scripts/assets.py"""
import json, os
import pymupdf
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..'); CD = f'{R}/assets/cards'; Z = 4


def agents():
    box = (24, 130, 1400, 1450); Image.open(f'{R}/assets/dl/agents_raw.png').convert('RGB').crop(box).save(f'{CD}/agents.png')
    mv = lambda rs: [[r[0] - box[0], r[1] - box[1], r[2] - box[0], r[3] - box[1]] for r in rs]
    return [mv([[42, 300, 852, 352]]),                       # "A simple, open format for guiding coding agents,"
            mv([[464, 444, 830, 492]])]                      # "README for agents"


def note():
    d = pymupdf.open(f'{R}/assets/dl/remark.pdf'); pg = d[0]
    a = pg.search_for('I believe I have, working with Claude, discovered a proof'); b = pg.search_for('far greater.')   # whole first two paragraphs, never a half-cut line
    clip = pymupdf.Rect(pg.rect.x0 + 60, a[0].y0 - 70, pg.rect.x1 - 60, b[0].y1 + 6)
    pg.get_pixmap(matrix=pymupdf.Matrix(Z, Z), clip=clip, alpha=False).save(f'{CD}/note.png')
    rect = lambda q: [(q.x0 - clip.x0) * Z - 6, (q.y0 - clip.y0) * Z - 2, (q.x1 - clip.x0) * Z + 6, (q.y1 - clip.y0) * Z + 4]
    def merge(qs):
        rs = sorted([rect(q) for q in qs], key=lambda r: (round(r[1]), r[0])); out = []
        for r in rs:
            if out and abs(out[-1][1] - r[1]) < 6: out[-1][2] = max(out[-1][2], r[2])
            else: out.append(list(r))
        return out
    proof = pg.search_for('discovered a proof', clip=clip) + pg.search_for('of the Riemann', clip=clip)[-1:]
    proof += [q for q in pg.search_for('Hypothesis.', clip=clip) if q.y0 > proof[0].y0 + 2][:1]
    claude = pg.search_for('working with Claude', clip=clip)
    return [merge(proof), merge(claude)]


def main():
    os.makedirs(CD, exist_ok=True)
    meta = {'agents': dict(marks=agents(), dark=True), 'note': dict(marks=note(), dark=False)}
    json.dump(meta, open(f'{CD}/cards.json', 'w'), indent=1)
    for k, v in meta.items(): print(k, Image.open(f'{CD}/{k}.png').size, v['marks'])


if __name__ == '__main__':
    main()
