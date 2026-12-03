"""Software Factories part 6 (IMG_0049 + IMG_0050: Craft Anything, the open-source "software factory" behind the ArtCraft apps),
RPN pixel variant in the HIGH-CONTRAST look (kit.py), sister img0047-rpn. Two reels from the same lines in two orders (cut.py
REELS 'a' hook-first, 'b' payoff-first). The split top is Harnoor's own screen recordings (screens.py: the GitHub repo, the
getartcraft.com page, PhotoCraft on his Mac, his Claude session on the repo) plus the getartcraft.com/apps capture.
Opening title ("PART 6 SOFTWARE / FACTORIES") is its own layer (title.mov, lane 3). Series burst (img0046's factory workers).
Usage: <venv>/python build.py <reel> [all|runs|captions|stills t ...]"""
import json, os, subprocess, sys
from multiprocessing import get_context
from kit import *
from PIL import ImageFilter
from layout import xform

REEL = sys.argv[1] if len(sys.argv) > 1 else 'a'
ED = f'{R}/edit/{REEL}'; OUT = f'{R}/renders/{REEL}'; os.makedirs(OUT, exist_ok=True)
SCR = os.path.expanduser('~/.cache/fast-rpn')
CD = f'{R}/assets/cards'; CM = json.load(open(f'{CD}/cards.json'))
END_CARD = 0   # Harnoor deleted the 2.5 s cheat sheet on IMG_0047: end on the CTA. Set 75 to put it back.
PIECES = json.load(open(f'{ED}/pieces.json')); OW = json.load(open(f'{ED}/out_words.json')); FACES = json.load(open(f'{ED}/faces.json'))
WI = {(w['src'], w['i']): w for w in OW}
t_ = lambda i, src='a': WI[(src, i)]['s']
e_ = lambda i, src='a': WI[(src, i)]['e']
SPEECH = sum(p['frames'] for p in PIECES); TOTAL = SPEECH + END_CARD
RUNS = []
for p in PIECES:
    a = round(p['out0'] * FPS); b = a + p['frames']
    if RUNS and RUNS[-1][0] == p['mode'] and RUNS[-1][2] == a: RUNS[-1][2] = b
    else: RUNS.append([p['mode'], a, b])
from layout import FULL_HEAD
FH = FULL_HEAD.get(REEL, 0)
if FH: RUNS[0][1] = FH; RUNS.insert(0, ['full', 0, FH])
if END_CARD: RUNS.append(['end', SPEECH, TOTAL])
mode_at = lambda t: next((m for m, a, b in RUNS if a <= round(t * FPS) < b), 'end')
runs_of = lambda m: [(a / FPS, b / FPS) for mm, a, b in RUNS if mm == m]
pin = lambda i, src='a': next(p['out0'] for p in PIECES if p['w0'] == i and p['src'] == src)
piece_at = lambda t: next(k for k, p in enumerate(PIECES) if p['out0'] - 1e-6 <= t < p['out0'] + p['frames'] / FPS + 1e-6)


# ---------------- cards ----------------
_cards = {}


def card(name, maxw, maxh):
    k = (name, maxw, maxh)
    if k not in _cards:
        im = Image.open(f'{CD}/{name}.png').convert('RGBA'); c, s = page_card(im, maxw, maxh, r=26 if name in ('x_post', 'linden', 'deal', 'tbpn', 'update') else 0)
        _cards[k] = (c, [[[v * s for v in r] for r in ph] for ph in CM.get(name, {}).get('marks', [])])
    return _cards[k]


_full = {}


def full_im(name):
    if name not in _full: _full[name] = Image.open(f'{CD}/{name}.png').convert('RGBA')
    return _full[name]


def page(name, t, marks_at=(), h=SEAM, maxw=960, maxh=780, src=None, cy=None, push=0.035, mdur=0.33, co=False, logo_top=None):
    """card centred in a canvas of height h; hard cut in (reference treatment), slow push, marker wipes at marks_at[i]
    (beat-relative; a (start, end) pair wipes over that span)"""
    fr = base(h); c, mk = card(name, maxw, maxh); c = c.copy()
    for i, m in enumerate(marks_at):
        if m is None or i >= len(mk): continue
        a, b = m if isinstance(m, tuple) else (m, m + mdur)
        marker(c, mk[i], (t - a) / max(0.1, b - a), dark=CM.get(name, {}).get('dark', False))
    z = 1 + push * clamp(t / 4.0); c = c.resize((round(c.width * z), round(c.height * z)), Image.LANCZOS)
    cy = cy if cy is not None else (h / 2 - (24 if src else 0))
    if co: cy = 70 + c.height / 2
    paste_c(fr, shadow(c), 540, cy)
    if src: tag(fr, src, cx=540, y=cy + c.height / 2 + 22, size=28)
    if logo_top:
        lg = logo(logo_top, 70); paste_c(fr, lg, 540, cy - c.height / 2 - 70)
    if co:                                   # magnified callout of the phrase being read (the latest mark that has started)
        live = [(i, m) for i, m in enumerate(marks_at) if m is not None and t >= (m[0] if isinstance(m, tuple) else m)]
        if live:
            i, m = live[-1]; a, b = m if isinstance(m, tuple) else (m, m + mdur)
            ci = callout(full_im(name), CM[name]['marks'][i], (t - a) / max(0.1, b - a), pad=3, maxw=960, maxscale=1.6)
            paste_c(fr, shadow(ci), 540, (cy + c.height / 2 + 70 + h - 40) / 2 + 10)
    return fr


# ---------------- the match-cut burst (match-cut-intro skill: 4 frames an image, pinned to his head) ----------------
# "10x engineers" (series burst from img0038): six famous engineers on "software factories" (~2.6 s), CC0/CC BY on Wikimedia Commons
# (assets/burst/SOURCES.json), cutting out of and back into Harnoor's head inside the opening face piece.
PORTRAITS = [('Riveter_at_work_at_the_Douglas_Aircraft_Corporation_plant_in.jpg', (423, 365, 143, 143)),
             ('Harriet_Haberman_left_an_office_job_to_take_her_place_on_the.jpg', (326, 213, 92, 92)),
             ('Inspector_on_the_final_assembly_line_of_Bell_Airacobras_8d18.jpg', (519, 368, 361, 361)),
             ('Flower_in_hair__Betty_Gumbetter_adds_glamour_to_the_assembly.jpg', (553, 153, 111, 111)),
             ('Metal_parts_are_placed_on_masonite_1a35307v.jpg.jpg', (643, 280, 123, 123)),
             ('Woman_working_on_an_airplane_motor_at_North_American_Aviatio.jpg', (506, 179, 95, 95))]   # series burst from img0046 (PD, assets/burst/SOURCES.json)
BU = dict(at=('a', 50), items=[p for p, _ in PORTRAITS], credit='FACTORY PHOTOS: LIBRARY OF CONGRESS / OWI, NARA (PUBLIC DOMAIN) VIA COMMONS')
FPI = 4
B0 = round(t_(50, 'a') * FPS)              # on "software factory" ("This guy is back with his software factory"), inside the full-face laptop piece
_k0 = piece_at(B0 / FPS + 0.01); assert PIECES[_k0]['mode'] == 'face' and B0 + FPI * len(PORTRAITS) <= round(PIECES[_k0]['out0'] * FPS) + PIECES[_k0]['frames'], 'burst must stay inside one face piece'
_bp = PIECES[piece_at(B0 / FPS + 0.01)]; LAND = xform(_bp['mode'], FACES[piece_at(B0 / FPS + 0.01)])
TARGET = LAND['face_c']; SIZE = round(LAND['face_w'])
B1 = B0 + FPI * len(PORTRAITS)
for _k, (_m, _a, _b) in enumerate(RUNS):     # the burst gets its own graphics run, cut out of the camera run around it
    if _m in ('face', 'split') and _a <= B0 and B1 <= _b:
        RUNS[_k:_k + 1] = [r for r in ([_m, _a, B0], ['full', B0, B1], [_m, B1, _b]) if r[2] > r[1]]; break
_bimgs = {}


def burst_frame(k):
    if k not in _bimgs:
        fn, (x, y, w, h) = PORTRAITS[k]; im = Image.open(f'{R}/assets/burst/{fn}').convert('RGBA')
        kk = SIZE / w; lg = im.resize((max(1, round(im.width * kk)), max(1, round(im.height * kk))), Image.LANCZOS)
        cv = max(W / im.width, H / im.height); fr = im.resize((round(im.width * cv), round(im.height * cv)), Image.LANCZOS)   # blurred cover fill: no dark strip when the pinned photo doesn't reach an edge
        fr = fr.crop(((fr.width - W) // 2, (fr.height - H) // 2, (fr.width - W) // 2 + W, (fr.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(40)); fr.alpha_composite(lg, (round(TARGET[0] - (x + w / 2) * kk), round(TARGET[1] - (y + h / 2) * kk)))
        cr = text_im(BU['credit'], 21, INK, vt=True, track=1)
        ImageDraw.Draw(fr).rectangle([40, 1800, 40 + cr.width + 28, 1840], fill=(0, 0, 0, 190)); fr.alpha_composite(cr, (54, 1820 - cr.height // 2))
        _bimgs[k] = fr
    return _bimgs[k]


# ---------------- beats ----------------
SFX = []
CAP_X = {}
CAP_Y = {}

HF = f'{R}/renders/hf_frames'   # HyperFrames render of hf/index.html (1080x960, 30 fps, frame index = reel time)
HF_N = len(os.listdir(HF)) if os.path.isdir(HF) else 0


def hf(t):
    return Image.open(f'{HF}/{min(HF_N - 1, round(t * FPS)):04d}.png').convert('RGBA')


from screens import DEFS
SD = f'{R}/renders/scr'; NFR = {k: len(os.listdir(f'{SD}/{k}')) for k in DEFS}
_scr = {}


def scr_im(key, i):
    k = (key, min(NFR[key] - 1, i))
    if k not in _scr:
        if len(_scr) > 400: _scr.clear()
        _scr[k] = Image.open(f'{SD}/{key}/{k[1]:04d}.png').convert('RGBA')
    return _scr[k]


def screen(key, r, push=0.06, focus=(0.5, 0.35), marks=()):
    """a screen-recording insert: plays from its first frame (freezes on the last), slow push toward focus, accent boxes
    around named things (marks = ((mark name, start s beat-relative), ...)), source tag top left"""
    im = scr_im(key, round(r * FPS)).copy(); _, _, _, cx, cy, cw, ch, _, tg, mk = DEFS[key]; sx, sy = im.width / cw, im.height / ch
    d = ImageDraw.Draw(im)
    for nm, at in marks:
        a = ease((r - at) / 0.2)
        if a <= 0: continue
        x0, y0, x1, y1 = mk[nm]; g = (1 - a) * 30
        x0, y0, x1, y1 = (x0 - cx) * sx - g, (y0 - cy) * sy - g, (x1 - cx) * sx + g, (y1 - cy) * sy + g
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle([x0, y0, x1, y1], fill=ACC + (int(60 * a),)); im.alpha_composite(ov)
        d.rectangle([x0, y0, x1, y1], outline=ACC + (int(255 * a),), width=9)
    z = 1 + push * clamp(r / 6); w_, h_ = im.width / z, im.height / z
    fr = im.crop((round((im.width - w_) * focus[0]), round((im.height - h_) * focus[1]), round((im.width - w_) * focus[0] + w_), round((im.height - h_) * focus[1] + h_))).resize((W, SEAM), Image.LANCZOS)
    tag(fr, tg, x=24, y=24, size=26)
    return fr


def beats_main():
    """same word -> visual mapping in both reels (cut.py: 'a' and 'b' use the same lines in another order)"""
    p68, p88, p121, p112, p135, p73 = pin(68, 'a'), pin(88, 'a'), pin(121, 'a'), pin(112, 'b'), pin(135, 'b'), pin(73, 'b')
    w93, w113, w144 = t_(93, 'a'), t_(113, 'a'), t_(144, 'b')
    top = [
        (p68, p88, lambda r: screen('repo', r, focus=(0.45, 0.05))),                       # "This guy used the reverse engineering harness which he built himself."
        (p88, w93, lambda r: screen('home', r, focus=(0.5, 0.45))),                        # "He calls it Craft Anything."
        (w93, w113, lambda r: screen('shape', r, focus=(0.2, 0.25))),                      # "it takes screenshot of the original app ... testing that"  (Study -> capture screenshots at 3 widths)
        (w113, p121, lambda r: screen('pcstart', r, focus=(0.5, 0.4))),                   # "Let's say you're trying to clone Adobe app."  (PhotoCraft)
        (p121, pin(140, 'a'), lambda r: screen('lessons', r, focus=(0.2, 0.1))),           # "If the screenshots ... match ..., then the verification passes."  (the harness checks the work, not the agent)
        (p112, p112 + 99, lambda r: screen('apps', r, focus=(0.2, 0.6), marks=(('photo', t_(122, 'b') - p112), ('pdf', t_(124, 'b') - p112)))),   # "reverse engineer Adobe Photoshop, Adobe Reader"
        (p135, w144, lambda r: screen('pcthumb', r, focus=(0.4, 0.55))),                   # "and it works like magic and lighter weight" (his own thumbnail open in PhotoCraft)
        (w144, w144 + 99, lambda r: screen('apps', r, push=0.04, focus=(0.3, 0.4), marks=(('rust', t_(145, 'b') - w144),))),   # "in Rust programming language"
        (p73, p73 + 99, lambda r: screen('prompt', r, focus=(0.5, 0.2))),                  # "copy the code in your repo and learn from how he reverse engineers anything"
    ]
    top.sort(key=lambda x: x[0])
    for k in range(len(top) - 1): top[k] = (top[k][0], min(top[k][1], top[k + 1][0]), top[k][2])
    top[-1] = (top[-1][0], min(top[-1][1], SPEECH / FPS), top[-1][2])
    SFX[:] = [('swell', p68), ('tick', p88), ('tick', w93), ('tick', w113), ('tick', p121), ('swell', p112), ('tick', t_(122, 'b')), ('tick', t_(124, 'b')),
              ('tick', p135), ('tick', t_(145, 'b')), ('swell', p73)]
    return top


TOP = beats_main()
TOP_LABEL = {}
for _a, _b, _fn in TOP:
    _k = _fn.__code__.co_consts; TOP_LABEL[round(_a * FPS)] = next((c for c in _k if isinstance(c, str) and c in DEFS), 'insert')
NICE = {'repo': 'GitHub repo (screen rec)', 'home': 'getartcraft.com Craft Anything (screen rec)', 'shape': 'Claude session, factory shape (screen rec)',
        'pcstart': 'PhotoCraft start screen (screen rec)', 'lessons': 'Claude session, verification lessons (screen rec)', 'apps': 'getartcraft.com/apps page',
        'pcthumb': 'PhotoCraft with his thumbnail (screen rec)', 'prompt': 'Claude session, his prompt (screen rec)'}
for _a in sorted(round(a * FPS) for a, _, _ in TOP):   # PR #29: one overlay per clip -> cut a graphics run where its insert changes
    for _k, (_m, _x, _y) in enumerate(RUNS):
        if _m == 'split' and _x < _a < _y: RUNS[_k:_k + 1] = [[_m, _x, _a], [_m, _a, _y]]; break
label_at = lambda f: NICE.get(TOP_LABEL[max(k for k in TOP_LABEL if k <= f)], 'insert')


# ---------------- opening title (own layer) ----------------
# Structure from the reference (small logo + a word on line 1, one huge heavy word on line 2, white, high in frame), drawn in
# the series' pixel type. Max 5 words; on screen from frame 0 (settled by frame 12), until the burst cuts in.
TITLE = dict(logo=None, l1=f'PART {EP} SOFTWARE', l2='FACTORIES', end=75)   # 2.5 s, then the seam captions take over   # series title: part label in VT accent + series name; same on all 5 steps
TITLE_Y = (170, 300)   # full-face open: above his head (hair top ~420), dark band from the top
# Cold open (opener.py): Lauren Tan's own line plays first, OPEN frames, before reel time 0. Everything here stays in reel
# time; finish.py shifts it. The title starts on her clip (frame 0 of the output) and holds through the hook to the burst.
OPJ = f'{OUT}/opener.json'; OPEN = json.load(open(OPJ))['frames'] if os.path.exists(OPJ) else 0


def title_frame(t, end=None):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if t * FPS >= (end or TITLE['end']) - 1e-6: return fr
    g = Image.new('L', (1, 560)); g.putdata([int(235 * (1 - y / 560) ** 1.3) for y in range(560)])      # dark band from the top (full-face open)
    sh = Image.new('RGBA', (W, 560), (0, 0, 0, 255)); sh.putalpha(g.resize((W, 560)))
    fr.alpha_composite(fade(sh, ease(t / 0.2)), (0, 0))
    lg = logo(TITLE['logo'], 64, maxw=220) if TITLE['logo'] else Image.new('RGBA', (1, 1), (0, 0, 0, 0)); num, word = TITLE['l1'].rsplit(' ', 1)
    n_im = text_im(num, 118, ACC, vt=True, track=2); w_im = text_im(word, 74, INK, track=4)
    l1 = Image.new('RGBA', (lg.width + 28 + n_im.width + 24 + w_im.width, max(lg.height, n_im.height, w_im.height)), (0, 0, 0, 0))
    l1.alpha_composite(lg, (0, (l1.height - lg.height) // 2)); l1.alpha_composite(n_im, (lg.width + 28, (l1.height - n_im.height) // 2))
    l1.alpha_composite(w_im, (lg.width + 52 + n_im.width, (l1.height - w_im.height) // 2 + 4))
    l2 = text_im(TITLE['l2'], 206, INK, track=10, wt='Bold')
    if l2.width > 980: l2 = l2.resize((980, round(l2.height * 980 / l2.width)), Image.NEAREST)   # long word: fit the frame, keep the pixel edges
    slide_in(fr, l1, 540 - l1.width / 2, TITLE_Y[0] - l1.height / 2, t + 0.05)
    slide_in(fr, l2, 540 - l2.width / 2, TITLE_Y[1] - l2.height / 2 + 30, t - 0.06)
    return fr


# ---------------- end card ----------------
CHEAT = (f'SOFTWARE FACTORIES // PART {EP}', [
    ('CA', 'CRAFT ANYTHING', 'STUDY > BUILD > CHECK > REFINE', []),
    ('GH', '45.6K STARS', 'STORYTOLD/CRAFT-ANYTHING · NOV 29 2026', []),
    ('17', 'ARTCRAFT APPS', 'PHOTOCRAFT · FILMCRAFT · PDFCRAFT · PURE RUST', []),
    ('LOOP', 'VERIFICATION LOOPS', 'THE HARNESS CHECKS THE WORK, NOT THE AGENT', []),
    ('YOU', 'STEAL THE LOOP', 'CRATES/AI/SRC/REBUILD + DOCS/PITFALLS.MD', [])])


def cheat(t):
    fr = base(H); title, rows = CHEAT; y = 250
    paste_c(fr, mixed(title, 64, INK, track=5), 540, y)
    paste_c(fr, text_im('CHEAT SHEET // SCREENSHOT THIS', 34, DIM, vt=True, track=3), 540, y + 76)
    for k, (nm, chp, note, cos) in enumerate(rows):
        a = ease((t - 0.1 - k * 0.12) / 0.2)
        if a <= 0: continue
        yy = 420 + k * 236; row = Image.new('RGBA', (920, 210), (0, 0, 0, 0)); d = ImageDraw.Draw(row)
        row.alpha_composite(text_im(f'0{k + 1}', 44, ACC, vt=True), (0, 6))
        row.alpha_composite(mixed(nm, 46, INK, track=3), (80, 6))
        ci = text_im(chp, 44, GRAPH, vt=True, track=2); d.rectangle([80, 72, 80 + ci.width + 28, 72 + 58], fill=ACC)
        row.alpha_composite(ci, (94, 72 + (58 - ci.height) // 2))
        row.alpha_composite(text_im(note, 30, DIM, vt=True, track=2), (80, 148))
        lx = 920
        for co in reversed(cos):
            im = logo(co, 44, maxw=200); lx -= im.width; row.alpha_composite(im, (lx, 6 + (44 - im.height) // 2)); lx -= 24
        fr.alpha_composite(fade(row, a), (100, yy))
    if t > 0.8: paste_c(fr, text_im('SOURCES: GITHUB.COM/STORYTOLD/CRAFT-ANYTHING · GETARTCRAFT.COM/APPS', 26, DIM, vt=True, track=2), 540, 1660)
    diff_seam(fr, 1790)
    return fr


def run_frame(f):
    t = f / FPS; m = mode_at(t)
    if m == 'end': return cheat(t - SPEECH / FPS)
    if B0 <= f < B1: return burst_frame((f - B0) // FPI)
    k = max(k for k, (a, b, fn) in enumerate(TOP) if a - 1e-6 <= t); a, b, fn = TOP[k]; im = fn(t - a)
    if m == 'full':
        assert im.size == (W, H), (f, m, k, im.size); return im
    assert im.size == (W, SEAM), (f, m, k, im.size)
    diff_seam(im); out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.paste(im, (0, 0)); return out


# ---------------- captions ----------------
def cw(w): return w['w'].strip('.,?!:').upper()


SIGN = []
SIGN_I = set()


def chunks():
    out, cur = [], []
    for w in [w for w in OW if not ((w['src'], w['i']) in SIGN_I)]:
        txt = ' '.join(cw(x) for x in cur + [w])
        if cur and (len(cur) >= 3 or len(txt) > 14 or cur[-1]['w'][-1] in '.,?!:' or w['i'] != cur[-1]['i'] + 1 or w['src'] != cur[-1]['src']):
            out.append(cur); cur = []
        cur.append(w)
    out.append(cur)
    caps = [(' '.join(cw(x) for x in c), c[0]['s'], c[-1]['e']) for c in out]
    end = t_(SIGN[0][1]) if SIGN else SPEECH / FPS
    return [(s, a, min(caps[i + 1][1] if i + 1 < len(caps) and caps[i + 1][1] - e < 0.6 else e + 0.25, end)) for i, (s, a, e) in enumerate(caps)]


CAPS = chunks()


VT_WORDS = {'CPU'}   # Pixelify's C reads as O in 'CPU': set it in VT323 (accent) like the numbers


def cap_im(s):
    return [text_im(p, 60, ACC, vt=True, track=1) if any(ch.isdigit() for ch in p) or p in VT_WORDS else text_im(p, 48, INK, track=2) for p in s.split(' ')]   # SemiBold: Bold closes the C at caption size (CPU read OPU)


def caption_frame(t):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0)); m = mode_at(t); f = round(t * FPS)
    if m == 'end' or B0 <= f < B1 or f < TITLE['end']: return fr   # seam caption stays off while the title sits on the seam
    if SIGN and t >= t_(SIGN[0][1]):
        k = max(j for j, (s, i) in enumerate(SIGN) if t >= t_(i) or j == 0); s, i = SIGN[k]
        tt = t - t_(i); im = text_im(s, 96 if len(s) < 10 else 80, INK if k != len(SIGN) - 1 else ACC, track=4); a = ease(tt / 0.13)
        sm = smear(shadow(im), 1 - a); fr.alpha_composite(fade(sm, min(1, a * 2)), (round(540 - im.width / 2 - (1 - a) * 160 - (sm.width - im.width - 6)), 1440))
        return fr
    c = next((c for c in CAPS if c[1] - 1e-6 <= t < c[2]), None)
    if not c: return fr
    cy = next((y for (a, b), y in CAP_Y.items() if a - 1e-6 <= t < b), {'split': SEAM, 'full': 1352, 'face': 1500}[m])
    ims = cap_im(c[0]); cx = next((x for (a, b), x in CAP_X.items() if a - 1e-6 <= t < b), 540)
    if cx == 540: box_caption(ims, cy, fr)
    else:
        tmp = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); box_caption(ims, 100, tmp); bb = tmp.getbbox()
        fr.alpha_composite(tmp.crop(bb), (round(cx - (bb[2] - bb[0]) / 2), round(cy - 36)))
    return fr


def srt():
    ts = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}'
    allc = CAPS + [(s, t_(i), (t_(SIGN[j + 1][1]) if j + 1 < len(SIGN) else SPEECH / FPS)) for j, (s, i) in enumerate(SIGN)]
    allc = [(s, a + OPEN / FPS, e + OPEN / FPS) for s, a, e in allc]
    if OPEN: allc.insert(0, (json.load(open(OPJ))['text'], 0.0, OPEN / FPS))
    return '\n'.join(f'{k + 1}\n{ts(a)} --> {ts(e)}\n{s}\n' for k, (s, a, e) in enumerate(allc))


# ---------------- writers ----------------
def prores(path):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', path], stdin=subprocess.PIPE)


GFX = [r for r in RUNS if r[0] != 'face']


def render_run(k):
    m, a, b = GFX[k]; path = f'{OUT}/run_{k:02d}_{m}.mov'; pr = prores(path)
    for f in range(a, b): pr.stdin.write(run_frame(f).tobytes())
    pr.stdin.close(); pr.wait(); return path


def render_caps(_=None):
    pr = prores(f'{OUT}/captions.mov')
    for f in range(TOTAL): pr.stdin.write(caption_frame(f / FPS).tobytes())
    pr.stdin.close(); pr.wait(); return 'captions'


def render_title(_=None):
    pr = prores(f'{OUT}/title.mov')
    for f in range(OPEN + TITLE['end']): pr.stdin.write(title_frame(f / FPS, OPEN + TITLE['end']).tobytes())   # output time: from her first frame
    pr.stdin.close(); pr.wait(); return 'title'


def job(x): return render_caps() if x == 'cap' else render_title() if x == 'title' else render_run(x)


if __name__ == '__main__':
    what = sys.argv[2] if len(sys.argv) > 2 else 'all'
    for (a, b, _), (a2, _, _) in zip(TOP, TOP[1:]): assert b <= a2 + 1e-6, (a, b, a2)
    json.dump({'runs': RUNS, 'gfx': [[m, a, b, f'run_{k:02d}_{m}.mov'] for k, (m, a, b) in enumerate(GFX)], 'gfx_labels': [('burst: factory workers' if m == 'full' else label_at(a)) for m, a, b in GFX], 'sfx': SFX, 'total_frames': TOTAL,
               'speech_frames': SPEECH, 'captions': CAPS, 'open': OPEN, 'title': dict(file='title.mov', start=0, frames=OPEN + TITLE['end'], text=f"{TITLE['l1']} {TITLE['l2']}"), 'burst': dict(b0=B0, b1=B1, fpi=FPI, target=TARGET, size=SIZE, items=BU['items'])},
              open(f'{OUT}/runs.json', 'w'), indent=1)
    open(f'{OUT}/{REEL}.srt', 'w').write(srt())
    if what == 'cheat':      # off the timeline (END_CARD = 0, Harnoor's IMG_0045 pass); delivered as a still
        cheat(2.0).convert('RGB').save(f'{OUT}/cheat_sheet.png'); sys.exit()
    if what == 'stills':
        d = f'{SCR}/st_sf0049_{REEL}'; os.makedirs(d, exist_ok=True)
        for t in map(float, sys.argv[3:]):
            fr = run_frame(round(t * FPS)) if mode_at(t) != 'face' else Image.new('RGBA', (W, H), (60, 60, 60, 255))
            bg = Image.new('RGBA', (W, H), (60, 60, 60, 255)); bg.alpha_composite(fr); bg.alpha_composite(caption_frame(t)); bg.alpha_composite(title_frame(t)); bg.convert('RGB').resize((540, 960)).save(f'{d}/g_{t:05.2f}.png')
        sys.exit()
    jobs = ([] if what == 'captions' else list(range(len(GFX)))) + ([] if what == 'runs' else ['cap', 'title'])
    with get_context('fork').Pool(6) as pool: print(pool.map(job, jobs))
