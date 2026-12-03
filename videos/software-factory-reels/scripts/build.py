"""Graphics for the Software Factories reels (cut from the long form; RPN pixel, series high-contrast look from img0045/0047/sf-0049-0050).
Adapted from free-claude-code-reels/scripts/build.py. 24 fps (IMG_0059 is 24p). Every overlay is its own ProRes 4444 alpha file:
  run_NN_<mode>.mov : split top half (his own screen recording / a real page) + the series conveyor seam, and the match-cut burst -> lane 1 "Top"
  captions.mov      : 1-3 word ALL CAPS captions                                                                      -> lane 2 "Captions"
  title.mov         : the 4-5 word opening title (frame 0 until the burst)                                            -> lane 3 "Title"
  name_*.mov        : name cards                                                                                      -> lane 4
Screen time = camera time + 1.4145 - 7.3e-6 * cam + 0.0338 (the long form's sync). Crops are (x, y, w, h) in 3456x2234 screen px,
fitted into the 1080x960 top half on the black floor. Crops keep out the menu bar, Dia's toolbar, the dock, the Claude Code window
title ("DevRelCal repository clone") and the "events-calendar" scaffold text (privacy: work repo).
Usage: <venv>/python build.py <reel> [all|stills t ...]"""
import json, os, subprocess, sys
from multiprocessing import get_context
from kit import *
from PIL import ImageFilter
from layout import xform
from cut import SCREEN, SRC

REEL = sys.argv[1] if len(sys.argv) > 1 else 'prs'
ED = f'{R}/edit/{REEL}'; OUT = f'{R}/renders/{REEL}'; os.makedirs(OUT, exist_ok=True)
CACHE = os.path.expanduser(f'~/.cache/fast-rpn/sfr_{REEL}'); os.makedirs(CACHE, exist_ok=True)
scr_t = lambda cam: cam + 1.4145 - 0.0000073 * cam + 0.0338
PIECES = json.load(open(f'{ED}/pieces.json')); OW = json.load(open(f'{ED}/out_words.json')); FACES = json.load(open(f'{ED}/faces.json'))
WI = {(w['src'], w['i']): w for w in OW}
t_ = lambda i, src='cam': WI[(src, i)]['s']
e_ = lambda i, src='cam': WI[(src, i)]['e']
pin = lambda i, src='cam': next(p['out0'] for p in PIECES if p['src'] == src and p['w0'] <= i <= p['w1'])
pend = lambda i, src='cam': next(p['out0'] + p['frames'] / FPS for p in PIECES if p['src'] == src and p['w0'] <= i <= p['w1'])
TOTAL = SPEECH = sum(p['frames'] for p in PIECES)
RUNS = []
for p in PIECES:
    a = round(p['out0'] * FPS); b = a + p['frames']
    if RUNS and RUNS[-1][0] == p['mode'] and RUNS[-1][2] == a: RUNS[-1][2] = b
    else: RUNS.append([p['mode'], a, b])
mode_at = lambda t: next((m for m, a, b in RUNS if a <= round(t * FPS) < b), 'face')
piece_at = lambda t: next(k for k, p in enumerate(PIECES) if p['out0'] - 1e-6 <= t < p['out0'] + p['frames'] / FPS - 1e-6)

# ---------------- screen crops (x, y, w, h) in screen px ----------------
NOT_THIS = (600, 540, 1500, 940)       # "02 Not this": coding agent -> PR crossed out, "≠ software factory" (cam 70 still)
POCOCK = (160, 270, 2160, 1000)        # Matt Pocock's post (his joke timeline, "here is my software factory" marked) (cam 80 still)
CYCLE = (440, 470, 1640, 1370)         # "04 The whole cycle": spec -> build -> validation -> deploy -> learning (cam 220 still)
BOARD = (420, 330, 3000, 1720)         # his Excalidraw whiteboard (hype vs reality), live
CHART = (380, 260, 1860, 1580)         # Coinbase slide: title + "AI spend vs token usage" chart (source tag inside the slide)
BULLETS = (2180, 580, 1000, 360)       # Coinbase slide bullets: GLM 5.2, cache hit rate 5% -> 60%, routing
NPM = (140, 480, 3180, 1680)           # npmjs.com home (not signed in)
SANDBOX = (690, 1560, 1080, 480)       # Claude Code input box only: "/sandbox only allow following URLs / npm / example.com / badexample.com"


def fit_top(im, bg=True):
    """fit a crop into the 1080x960 top half, centred on the series black floor"""
    s = min(W / im.width, (SEAM - 40) / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    fr = base(SEAM) if bg else Image.new('RGBA', (W, SEAM), (0, 0, 0, 0)); fr.alpha_composite(im.convert('RGBA'), ((W - im.width) // 2, (SEAM - 20 - im.height) // 2)); return fr


def scr_frames(crop, s0, n):
    x, y, w, h = crop; key = f'{x}_{y}_{w}_{h}_{round(s0 * 100)}_{n}'; d = f'{CACHE}/scr_{key}'
    if not os.path.isdir(d) or len(os.listdir(d)) < n:
        os.makedirs(d, exist_ok=True)
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{s0:.3f}', '-t', f'{n / FPS + 0.5:.3f}', '-i', SCREEN,
                        '-vf', f'fps={FPS},crop={w}:{h}:{x}:{y}', '-frames:v', str(n), '-q:v', '2', f'{d}/%04d.jpg'], check=True)
    fs = sorted(os.listdir(d)); cache = {}

    def get(k):
        k = min(k, len(fs) - 1)
        if k not in cache: cache.clear(); cache[k] = fit_top(Image.open(f'{d}/{fs[k]}'))
        return cache[k].copy()
    return get


def still(cam, crop, label=None, ty=24):
    g = scr_frames(crop, scr_t(cam), 1); im = g(0)
    if label: tag(im, label, cx=540, y=ty, size=30)
    return lambda t: im


def scr_sync(crop, a, b, label=None):
    """screen in sync with the camera piece(s) under it"""
    ks = [k for k, p in enumerate(PIECES) if p['out0'] < b - 1e-6 and p['out0'] + p['frames'] / FPS > a + 1e-6]
    gens = {k: scr_frames(crop, scr_t(PIECES[k]['in']), PIECES[k]['frames'] + 1) for k in ks}

    def f(t):
        k = piece_at(t); p = PIECES[k]; im = gens[k](round((t - p['out0']) * FPS))
        if label: tag(im, label, cx=540, y=24, size=30)
        return im
    return f


# ---------------- the Amazon proof page (TechRadar, Mar 11 2026): headline + key bullets, one mark ----------------
def techradar():
    raw = Image.open(f'{R}/assets/pages/techradar_raw.png').convert('RGBA')
    head = raw.crop((60, 1000, 1300, 1370)); bul = raw.crop((60, 2380, 1300, 2650))
    card = Image.new('RGBA', (1240, 370 + 270 + 30), (255, 255, 255, 255)); card.alpha_composite(head, (0, 0)); card.alpha_composite(bul, (0, 400))
    s = 960 / card.width; card = card.resize((960, round(card.height * s)), Image.LANCZOS)
    mark_y = (400 + 185 - 2, 400 + 245 + 2)          # "Senior human oversight now required for code changes"
    rect = (round(40 * s), round(mark_y[0] * s), round(1080 * s), round(mark_y[1] * s))

    def f(t, a):
        im = card.copy(); marker(im, [rect], min(1, max(0, (t - a - 0.6) / 0.5)))
        fr = base(SEAM); paste_c(fr, shadow(im), 540, 470); tag(fr, 'TECHRADAR PRO · MARCH 11, 2026', cx=540, y=SEAM - 90, size=30); return fr
    return f


# ---------------- the match-cut burst (4-5 frames each, pinned to his head on the landing frame) ----------------
FCC = f'{R}/../free-claude-code-reels/assets/burst'; TH = f'{R}/../software-factory-longform/assets/thumbs'
THUMBS = [(f'{TH}/t{k}_x4.png', tuple(v * 4 for v in b)) for k, b in enumerate([(253, 39, 58, 58), (152, 26, 58, 58), (265, 32, 70, 70), (180, 34, 60, 60),
                                                                                 (159, 35, 66, 66), (259, 44, 82, 82), (160, 46, 71, 71)])]
BURSTS = {
    # Meta, Google, Amazon: the companies he names (Commons, CC BY)
    'prs': ([(f'{FCC}/Mark_Zuckerberg_0.jpg', (264, 372, 774, 774)), (f'{FCC}/Sundar_Pichai_0.jpg', (230, 367, 548, 548)),
             (f'{FCC}/Mark_Zuckerberg_1.jpg', (292, 296, 761, 761)), (f'{R}/assets/burst/Andy_Jassy_2.jpg', (293, 249, 538, 538)),
             (f'{FCC}/Mark_Zuckerberg_2.jpg', (449, 279, 489, 489))], 'ZUCKERBERG · PICHAI · JASSY · WIKIMEDIA COMMONS, CC BY', 5, 880),
    # the long form's own burst: the AI Engineer software-factory talk thumbnails, on "software factories"
    'notthis': (THUMBS, 'THUMBNAILS: AI ENGINEER ON YOUTUBE', 3, 25),
    'sandbox': (THUMBS, 'THUMBNAILS: AI ENGINEER ON YOUTUBE', 3, 2072),
    # the AI labs whose tokens he means (the free-claude-code reels' set, Commons, CC BY)
    'tokens': ([(f'{FCC}/{fn}', b) for fn, b in [('Sam_Altman_0.jpg', (501, 300, 501, 501)), ('Dario_Amodei_0.jpg', (465, 461, 352, 352)),
                ('Jensen_Huang_0.jpg', (455, 490, 303, 303)), ('Satya_Nadella_0.jpg', (576, 183, 286, 286)), ('Sundar_Pichai_0.jpg', (230, 367, 548, 548)),
                ('Mark_Zuckerberg_2.jpg', (449, 279, 489, 489))]], 'ALTMAN · AMODEI · HUANG · NADELLA · PICHAI · ZUCKERBERG · WIKIMEDIA COMMONS, CC BY', 4, 1697),
}
PORTRAITS, CREDIT, FPI, BWORD = BURSTS[REEL]
B0 = round(t_(BWORD) * FPS); B1 = B0 + FPI * len(PORTRAITS)
_p0 = next(p for p in PIECES if p['w0'] <= BWORD <= p['w1'])
assert round(_p0['out0'] * FPS) <= B0 and B1 <= round(_p0['out0'] * FPS) + _p0['frames'], ('burst must stay inside one face piece', B0, B1)
_k0 = PIECES.index(_p0); LAND = xform(_p0['mode'], FACES[_k0]); TARGET = LAND['face_c']; SIZE = LAND['face_w']
for _k, (_m, _a, _b) in enumerate(RUNS):
    if _m == 'face' and _a <= B0 and B1 <= _b:
        RUNS[_k:_k + 1] = [r for r in ([_m, _a, B0], ['full', B0, B1], [_m, B1, _b]) if r[2] > r[1]]; break
_bimgs = {}


def burst_frame(k):
    if k not in _bimgs:
        fn, (x, y, w, h) = PORTRAITS[k]; im = Image.open(fn).convert('RGBA')
        kk = SIZE / w; lg = im.resize((max(1, round(im.width * kk)), max(1, round(im.height * kk))), Image.LANCZOS)
        if kk > 2: lg = lg.filter(ImageFilter.UnsharpMask(3, 60, 2))
        fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))    # black behind the pinned photo, never a blurred cover
        fr.alpha_composite(lg, (round(TARGET[0] - (x + w / 2) * kk), round(TARGET[1] - (y + h / 2) * kk)))
        cr = text_im(CREDIT, 22, INK, vt=True, track=1)
        ImageDraw.Draw(fr).rectangle([30, 1820, 30 + cr.width + 24, 1856], fill=(0, 0, 0, 190)); fr.alpha_composite(cr, (42, 1838 - cr.height // 2))
        _bimgs[k] = fr
    return _bimgs[k]


# ---------------- beats: (start, end, fn(t) -> 1080x960 top) ----------------
SFX = []
TITLES = {'prs': ("META CAN'T MERGE", '11,000 PRS'), 'notthis': ('WTF ARE SOFTWARE', 'FACTORIES?'),
          'sandbox': ('ONE BAD PACKAGE,', 'STOLEN KEYS'), 'tokens': ('MORE TOKENS,', 'LOWER COST')}


def beats():
    B = [(0, pin(PIECES[0]['w0']), None)]
    if REEL == 'prs':
        tr = techradar(); a = pin(975); b = pin(987)
        B += [(a, b, lambda t: tr(t, a)),
              (b, pend(1016), scr_sync(BOARD, b, pend(1016), 'MY WHITEBOARD · HYPE VS REALITY')),
              (pin(1036), pend(1258), scr_sync(BOARD, pin(1036), pend(1258), 'MY WHITEBOARD · HYPE VS REALITY'))]
        SFX.extend([('swell', a), ('tick', t_(992)), ('tick', t_(1047)), ('tick', t_(1244))])
    elif REEL == 'notthis':
        B += [(pin(186), pin(206), still(70, NOT_THIS, 'MY SLIDE · NOT THIS')),
              (pin(206), pend(255), still(80, POCOCK, 'MATT POCOCK ON X · NOV 16, 2026')),
              (pin(588), pend(622), still(220, CYCLE, 'MY SLIDE · AFTER TEREZA TÍŽKOVÁ, FACTORY'))]
        SFX.extend([('swell', pin(186)), ('tick', pin(206)), ('swell', pin(588)), ('tick', t_(610)), ('tick', t_(612))])
    elif REEL == 'sandbox':
        a = pin(2716); b = pend(2752)
        B += [(a, b, scr_sync(NPM, a, b, 'NPMJS.COM')),
              (pin(2774), pin(2793), still(1137.0, SANDBOX, 'CLAUDE CODE · /SANDBOX', ty=SEAM - 100)),
              (pin(2793), pin(2814), still(1137.0, SANDBOX, 'CLAUDE CODE · /SANDBOX', ty=SEAM - 100)),
              (pin(2814), pend(2820), still(1150.0, SANDBOX, 'CLAUDE CODE · /SANDBOX', ty=SEAM - 100))]
        SFX.extend([('swell', a), ('tick', t_(2741)), ('swell', pin(2774)), ('tick', t_(2799)), ('tick', t_(2817))])
    elif REEL == 'tokens':
        a = pin(1711); b = pin(1739)
        B += [(a, b, still(700.0, CHART, None)), (b, pend(1781), still(700.0, BULLETS, 'MY SLIDE · SOURCE: BRIAN ARMSTRONG ON X, JUNE 2026', ty=SEAM - 100))]
        SFX.extend([('swell', a), ('tick', t_(1720)), ('tick', b), ('tick', t_(1747))])
    return B


TOP = beats()


def run_frame(f):
    t = f / FPS; m = mode_at(t)
    if B0 <= f < B1: return burst_frame((f - B0) // FPI)
    k = max(k for k, (a, b, fn) in enumerate(TOP) if a - 1e-6 <= t and fn); a, b, fn = TOP[k]
    im = fn(t)
    assert im.size == (W, SEAM), (f, m, im.size)
    im = im.copy(); diff_seam(im); out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.paste(im, (0, 0)); return out


# ---------------- opening title (own layer): line 1 small, line 2 huge, in the black band above his head ----------------
TITLE = dict(l1=TITLES[REEL][0], l2=TITLES[REEL][1], end=B0)
TITLE_Y = (95, 175)


def tmixed(s, size, track):
    """title line: Pixelify caps; words with digits or a C (Pixelify's C reads as O at this size) in VT323 accent; FACTORIES stays Pixelify (series)"""
    vt = lambda p: any(c.isdigit() for c in p) or ('C' in p and 'FACTORIES' not in p)
    ims = [text_im(p, int(size * 1.3), ACC, vt=True, track=1) if vt(p) else text_im(p, size, INK, track=track) for p in s.split(' ')]
    sp = int(size * 0.38); w = sum(i.width for i in ims) + sp * (len(ims) - 1); h = max(i.height for i in ims)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); x = 0
    for i in ims: out.alpha_composite(i, (x, (h - i.height) // 2)); x += i.width + sp
    return out


def title_frame(t):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if t * FPS >= TITLE['end'] - 1e-6: return fr
    l1 = tmixed(TITLE['l1'], 54, 4)
    l2 = tmixed(TITLE['l2'], 112, 6)
    if l2.width > 980: l2 = l2.resize((980, round(l2.height * 980 / l2.width)), Image.NEAREST)
    slide_in(fr, l1, 540 - l1.width / 2, TITLE_Y[0] - l1.height / 2, t + 0.05)
    slide_in(fr, l2, 540 - l2.width / 2, TITLE_Y[1] - l2.height / 2 + 30, t - 0.06)
    return fr


# ---------------- name cards (own lane each) ----------------
CARDS = []
if REEL == 'tokens': CARDS.append(('name_armstrong', 4, t_(1720) - 0.1, pend(1738), 'BRIAN ARMSTRONG', 'CEO · COINBASE', 1730))
if REEL == 'prs': CARDS.append(('name_amazon', 4, t_(978) - 0.1, pend(986), 'AMAZON', 'SENIOR SIGN-OFF ON AI-ASSISTED CHANGES', 1730))


def card_frame(c, t):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0)); _, _, a, b, name, sub, y = c
    if not (a <= t < b): return fr
    k = min(ease((t - a) / 0.25), 1 - ease((t - b + 0.25) / 0.25))
    n = mixed(name, 52, INK, track=3); s_ = text_im(sub, 30, DIM, vt=True, track=2)
    w = max(n.width, s_.width) + 56; card = Image.new('RGBA', (w, 140), BOX + (236,)); d = ImageDraw.Draw(card)
    d.rectangle([0, 0, 7, 139], fill=ACC); d.rectangle([0, 0, w - 1, 139], outline=INK, width=3); d.rectangle([0, 0, 7, 139], fill=ACC)
    card.alpha_composite(n, (30, 24)); card.alpha_composite(s_, (30, 92))
    fr.alpha_composite(fade(card, k), (round(40 - (1 - k) * 60), y)); return fr


def cards_frame(t):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for c in CARDS: fr.alpha_composite(card_frame(c, t))
    return fr


# ---------------- captions ----------------
FIX = {'IS—': 'IS', 'YOU—': 'YOU', 'RUNNING—': 'RUNNING', 'DOCS.YOURWEBSITE.COM': 'DOCS.YOURSITE.COM'}


def cw(w):
    s = w['w'].strip('.,!:;—?').upper()
    return FIX.get(s, s)


def chunks():
    out, cur = [], []
    for w in OW:
        txt = ' '.join(cw(x) for x in cur + [w])
        if cur and (len(cur) >= 3 or len(txt) > 15 or cur[-1]['w'][-1] in '.,?!:' or w['i'] != cur[-1]['i'] + 1 or w['src'] != cur[-1]['src']):
            out.append(cur); cur = []
        cur.append(w)
    out.append(cur)
    caps = [(' '.join(cw(x) for x in c).strip(), c[0]['s'], c[-1]['e']) for c in out]
    return [(s, a, min(caps[i + 1][1] if i + 1 < len(caps) and caps[i + 1][1] - e < 0.6 else e + 0.25, SPEECH / FPS)) for i, (s, a, e) in enumerate(caps)]


CAPS = chunks()
VT_WORDS = {'CODE', 'CI/CD', 'COINBASE', 'CLAUDE', 'CEO', 'COST', 'COSTS', 'CATEGORY', 'CATEGORIZE', 'CODING', 'CHINESE', 'CHEAPER', 'CYCLE', 'CREATED', 'CREATING',
            'CANNOT', 'COMPANIES', 'COULD', 'CAN', 'CLOUD', 'CRASH'}


def cap_im(s):
    s = s.replace('SANDBOX', '/SANDBOX') if REEL == 'sandbox' else s
    return [text_im(p, 60, ACC, vt=True, track=1) if any(ch.isdigit() for ch in p) else (text_im(p, 58, INK, vt=True, track=1) if p in VT_WORDS else text_im(p, 46, INK, track=2))
            for p in s.split(' ') if p]


def caption_frame(t):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0)); m = mode_at(t); f = round(t * FPS)
    if B0 <= f < B1 or f < TITLE['end']: return fr
    c = next((c for c in CAPS if c[1] - 1e-6 <= t < c[2]), None)
    if not c or not c[0]: return fr
    cy = {'split': SEAM, 'full': 1650, 'face': 1720}[m]
    box_caption(cap_im(c[0]), cy, fr); return fr


def srt():
    ts = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}'
    return '\n'.join(f'{k + 1}\n{ts(a)} --> {ts(e)}\n{s}\n' for k, (s, a, e) in enumerate(CAPS))


# ---------------- writers ----------------
def prores(path):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', path], stdin=subprocess.PIPE)


GFX = [r for r in RUNS if r[0] != 'face']


def render_run(k):
    m, a, b = GFX[k]; path = f'{OUT}/run_{k:02d}_{m}.mov'; pr = prores(path)
    for f in range(a, b): pr.stdin.write(run_frame(f).tobytes())
    pr.stdin.close(); pr.wait(); return path


def render_layer(name, fn, a, b):
    pr = prores(f'{OUT}/{name}.mov')
    for f in range(a, b): pr.stdin.write(fn(f / FPS).tobytes())
    pr.stdin.close(); pr.wait(); return name


def job(x):
    if x == 'cap': return render_layer('captions', caption_frame, 0, TOTAL)
    if x == 'title': return render_layer('title', title_frame, 0, TITLE['end'])
    if isinstance(x, str) and x.startswith('card:'):
        c = next(c for c in CARDS if c[0] == x[5:]); return render_layer(c[0], lambda t, c=c: card_frame(c, t + c[2]), 0, round((c[3] - c[2]) * FPS))
    return render_run(x)


if __name__ == '__main__':
    what = sys.argv[2] if len(sys.argv) > 2 else 'all'
    for (a, b, _), (a2, _, _) in zip(TOP, TOP[1:]): assert b <= a2 + 1e-6, (a, b, a2)
    json.dump({'runs': RUNS, 'gfx': [[m, a, b, f'run_{k:02d}_{m}.mov'] for k, (m, a, b) in enumerate(GFX)], 'sfx': SFX, 'total_frames': TOTAL,
               'speech_frames': SPEECH, 'captions': CAPS, 'title': dict(file='title.mov', start=0, frames=TITLE['end'], text=f"{TITLE['l1']} {TITLE['l2']}"),
               'cards': [dict(file=f'{c[0]}.mov', lane=c[1], start=round(c[2] * FPS), frames=round((c[3] - c[2]) * FPS), text=c[4].title()) for c in CARDS],
               'burst': dict(b0=B0, b1=B1, fpi=FPI, target=TARGET, size=SIZE, items=[os.path.basename(p) for p, _ in PORTRAITS])},
              open(f'{OUT}/runs.json', 'w'), indent=1)
    open(f'{OUT}/{REEL}.srt', 'w').write(srt())
    print(REEL, 'burst', B0 / FPS, '-', B1 / FPS, 's; runs', RUNS)
    if what == 'stills':
        d = f'{CACHE}/stills'; os.makedirs(d, exist_ok=True); ims = []
        for t in map(float, sys.argv[3:]):
            bg = Image.new('RGBA', (W, H), (60, 60, 60, 255))
            if mode_at(t) != 'face' or B0 <= round(t * FPS) < B1: bg.alpha_composite(run_frame(round(t * FPS)))
            bg.alpha_composite(caption_frame(t)); bg.alpha_composite(title_frame(t)); bg.alpha_composite(cards_frame(t))
            ims.append(bg.convert('RGB').resize((360, 640)))
        sh = Image.new('RGB', (360 * len(ims), 640))
        for k, im in enumerate(ims): sh.paste(im, (k * 360, 0))
        sh.save(f'{d}/sheet.jpg'); print(f'{d}/sheet.jpg'); sys.exit()
    jobs = list(range(len(GFX))) + ['cap', 'title'] + [f'card:{c[0]}' for c in CARDS]
    with get_context('fork').Pool(6) as pool: print(pool.map(job, jobs))
