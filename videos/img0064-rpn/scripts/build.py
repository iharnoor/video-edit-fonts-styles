"""IMG_0064 reel ("inference guys just repackaging?"), standalone /fast reel, two orders (reel a / b), RPN pixel HIGH-CONTRAST
look (kit.py, cache coral), pipeline from img0056-rpn. Cold open: Nikhil Kamath's question (opener.py, before reel time 0).
Opening title "INFERENCE ENGINEER / HOTTEST FIELD?" on its own layer (title.mov, lane 3), over the cold open until the burst.
Burst: six NVIDIA H100 photos (Geekerwan, CC BY 3.0) pinned to his head, on "GPUs" (both).
Visuals: chips 01/02/03 for the three layers (own lane 4, one clip each), the vLLM PagedAttention post on the KV-cache line
(whole paragraph, marks on his words, magnified callout), and an own HyperFrames chart on the takeaway (vLLM's own numbers).
Usage: <venv>/python build.py <reel> [all|runs|captions|stills t ...]"""
import json, os, subprocess, sys
from multiprocessing import get_context
from kit import *
from PIL import ImageFilter
from layout import xform

REEL = sys.argv[1] if len(sys.argv) > 1 else 'main'
ED = f'{R}/edit/{REEL}'; OUT = f'{R}/renders/{REEL}'; os.makedirs(OUT, exist_ok=True)
SCR = os.path.expanduser('~/.cache/fast-rpn')
CD = f'{R}/assets/cards'; CM = json.load(open(f'{CD}/cards.json'))
END_CARD = 0   # Harnoor deleted the 2.5 s cheat sheet on IMG_0064: end on the CTA. Set 75 to put it back.
PIECES = json.load(open(f'{ED}/pieces.json')); OW = json.load(open(f'{ED}/out_words.json')); FACES = json.load(open(f'{ED}/faces.json'))
WI = {(w['src'], w['i']): w for w in OW}
t_ = lambda i, src='cam': WI[(src, i)]['s']
e_ = lambda i, src='cam': WI[(src, i)]['e']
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
pin = lambda i, src='cam': next(p['out0'] for p in PIECES if p['w0'] == i and p['src'] == src)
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
            ci = callout(full_im(name), CM[name]['marks'][i], (t - a) / max(0.1, b - a), pad=3, maxscale=CO_SCALE.get(name, 1.0))
            paste_c(fr, shadow(ci), 540, (cy + c.height / 2 + 70 + h - 40) / 2 + 10)
    return fr


CO_SCALE = {'kv': 1.25}   # the notice is 1404 px wide: the magnified line has to read on a phone


# ---------------- the match-cut burst (match-cut-intro skill: 4 frames an image, pinned to his head) ----------------
# Six NVIDIA H100 photos by Geekerwan (CC BY 3.0, Wikimedia Commons, assets/burst/SOURCES.json). Boxes = the card body (x, y, w, h) in 1280 px.
PORTRAITS = [('h100_001.jpg', (330, 70, 620, 620)), ('h100_006.jpg', (330, 50, 620, 620)), ('h100_008.jpg', (290, 70, 620, 620)), ('h100_013.jpg', (330, 90, 620, 620)), ('h100_022.jpg', (370, 90, 620, 620)), ('h100_029.jpg', (330, 130, 620, 620))]   # 620 px boxes: the whole card reads, not a crop of its fins
BU = dict(at=('cam', 16), items=[p for p, _ in PORTRAITS], credit='H100 PHOTOS: GEEKERWAN (CC BY 3.0) VIA WIKIMEDIA COMMONS')
FPI = 4
B0 = round(t_(BU['at'][1]) * FPS)                   # onset of "connections'" (~2.9 s): title from frame 0, burst inside the face piece "you cannot access your connections' data"
_bk = piece_at(B0 / FPS + 0.01)
assert B0 + FPI * len(PORTRAITS) <= round(PIECES[_bk]['out0'] * FPS) + PIECES[_bk]['frames'], 'burst must stay inside one camera piece'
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


def hf(t):   # t = seconds into the takeaway split piece
    return Image.open(f'{HF}/{min(HF_N - 1, round(t * FPS)):04d}.png').convert('RGBA')


def chip_im(num, label):
    n = text_im(num, 78, GRAPH, vt=True, track=2); w = text_im(label, 46, GRAPH, track=3)
    im = Image.new('RGBA', (n.width + 24 + w.width + 56, 104), ACC + (255,)); im.alpha_composite(n, (28, (104 - n.height) // 2))
    im.alpha_composite(w, (28 + n.width + 24, (104 - w.height) // 2 + 2)); ImageDraw.Draw(im).rectangle([0, 0, im.width - 1, im.height - 1], outline=INK, width=4)
    return shadow(im)


def chip_frame(t, which=None):
    """the three layers as chips, each its own lane-4 clip: lands on "Number N", holds >= 1.5 s, above his head (full face)"""
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for k, (num, label, a0, a1) in enumerate(CHIPS):
        if (which is not None and k != which) or not (a0 <= t < a1): continue
        land(fr, chip_im(num, label), 540, 170, t - a0)
        if t > a1 - 0.2: fr = fade(fr, (a1 - t) / 0.2)
    return fr


def beats_main():
    a1 = pin(113); pt = next(p for p in PIECES if p['src'] == 'cam' and p['w0'] <= 336 <= p['w1']); a2 = pt['out0']; off = pt['in'] - 142.733   # chart times are from word 314's piece start
    top = [
        (a1, _end(140), lambda r: page('kv', r, marks_at=((t_(115) - a1, e_(121) - a1), (t_(131) - a1, e_(137) - a1), (t_(138) - a1, e_(140) - a1)),
                                     maxw=1040, co=True, src='VLLM BLOG · PAGEDATTENTION, JUNE 2023')),
        (a2, _end(336), lambda r: hf(r + off)),
    ]
    SFX[:] = [('swell', a1), ('tick', t_(115)), ('tick', t_(131)), ('swell', a2), ('tick', t_(335))] + [('tick', c[2]) for c in CHIPS]
    return sorted(top, key=lambda x: x[0])


def _end(i):    # end of the camera piece that holds word i
    p = next(p for p in PIECES if p['src'] == 'cam' and p['w0'] <= i <= p['w1']); return p['out0'] + p['frames'] / FPS


CHIPS = [('01', 'GPU UTILIZATION', t_(38), t_(38) + 2.6), ('02', 'KV CACHE', t_(103), _end(108)), ('03', 'LATENCY VS THROUGHPUT', t_(181), _end(185) + 0.9)]
TOP = beats_main()


# ---------------- opening title (own layer) ----------------
# Structure from the reference (small logo + a word on line 1, one huge heavy word on line 2, white, high in frame), drawn in
# the series' pixel type. Max 5 words; on screen from frame 0 (settled by frame 12), until the burst cuts in.
TITLE = dict(logo=None, l1='INFERENCE ENGINEER', l2='HOTTEST FIELD?', end=B0 if REEL == 'a' else round(_end(368) * FPS))   # Harnoor: the hot-field line is the title (he says "another hot field right now")   # 4 words: the hook with the right date (he says \"28th\"; the page says Dec 20, 2026)
TITLE_Y = (150, 300)   # full-face open: above his head (hair top ~420), dark band from the top
# Cold open (opener.py): Nikhil Kamath's question plays first, OPEN frames, before reel time 0. Everything here stays in reel
# time; finish.py shifts it. The title starts on his clip (frame 0 of the output) and holds through the hook to the burst.
OPJ = f'{OUT}/opener.json'; OPEN = json.load(open(OPJ))['frames'] if os.path.exists(OPJ) else 0


def title_frame(t, end=None):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if t * FPS >= (end or TITLE['end']) - 1e-6: return fr
    g = Image.new('L', (1, 560)); g.putdata([int(235 * (1 - y / 560) ** 1.3) for y in range(560)])      # dark band from the top (full-face open)
    sh = Image.new('RGBA', (W, 560), (0, 0, 0, 255)); sh.putalpha(g.resize((W, 560)))
    fr.alpha_composite(fade(sh, ease(t / 0.2)), (0, 0))
    lg = logo(TITLE['logo'], 64, maxw=220) if TITLE['logo'] else Image.new('RGBA', (1, 1), (0, 0, 0, 0)); num, word = TITLE['l1'].rsplit(' ', 1)
    n_im = text_im(num, 74, INK, track=4); w_im = text_im(word, 74, ACC, track=4)
    l1 = Image.new('RGBA', (lg.width + 28 + n_im.width + 24 + w_im.width, max(lg.height, n_im.height, w_im.height)), (0, 0, 0, 0))
    l1.alpha_composite(lg, (0, (l1.height - lg.height) // 2)); l1.alpha_composite(n_im, (lg.width + 28, (l1.height - n_im.height) // 2))
    l1.alpha_composite(w_im, (lg.width + 52 + n_im.width, (l1.height - w_im.height) // 2 + 4))
    l2 = text_im(TITLE['l2'], 140, INK, track=6, wt='Bold')   # 9 letters at 206 needed a nearest-neighbour shrink that broke the B's
    if l2.width > 980: l2 = l2.resize((980, round(l2.height * 980 / l2.width)), Image.NEAREST)   # long word: fit the frame, keep the pixel edges
    slide_in(fr, l1, 540 - l1.width / 2, TITLE_Y[0] - l1.height / 2, t + 0.05)
    slide_in(fr, l2, 540 - l2.width / 2, TITLE_Y[1] - l2.height / 2 + 30, t - 0.06)
    return fr


# ---------------- end card ----------------
CHEAT = ('INFERENCE // 3 LAYERS', [      # not rendered (END_CARD = 0): kept for a cheat-sheet variant
    ('01', 'GPU UTILIZATION', 'DECODING IS MEMORY-BOUND: KEEP THE MATH BUSY', []),
    ('02', 'KV CACHE', 'GROWS WITH THE CONVERSATION (PAGEDATTENTION)', []),
    ('03', 'LATENCY VS THROUGHPUT', 'BIGGER BATCHES = CHEAPER TOKENS, SLOWER REPLIES', [])])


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
    if t > 0.8: paste_c(fr, text_im('SOURCE: VLLM BLOG, JUNE 2023', 26, DIM, vt=True, track=2), 540, 1660)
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
    for w in [w for w in OW if not (w['src'] == 'cam' and w['i'] in SIGN_I)]:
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
    if m == 'end' or B0 <= f < B1: return fr   # seam caption stays off while the title sits on the seam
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


def render_chip(k):
    _, _, a, b = CHIPS[k]; a, b = round(a * FPS), round(b * FPS); pr = prores(f'{OUT}/chip_{k + 1}.mov')
    for f in range(a, b): pr.stdin.write(chip_frame(f / FPS, k).tobytes())
    pr.stdin.close(); pr.wait(); return f'chip_{k + 1}'


def job(x): return render_caps() if x == 'cap' else render_title() if x == 'title' else render_chip(int(x[4:])) if str(x).startswith('chip') else render_run(x)

if __name__ == '__main__':
    what = sys.argv[2] if len(sys.argv) > 2 else 'all'
    for (a, b, _), (a2, _, _) in zip(TOP, TOP[1:]): assert b <= a2 + 1e-6, (a, b, a2)
    json.dump({'runs': RUNS, 'gfx': [[m, a, b, f'run_{k:02d}_{m}.mov'] for k, (m, a, b) in enumerate(GFX)], 'sfx': SFX, 'total_frames': TOTAL,
               'speech_frames': SPEECH, 'captions': CAPS, 'open': OPEN, 'title': dict(file='title.mov', start=0, frames=OPEN + TITLE['end'], text=f"{TITLE['l1']} {TITLE['l2']}"), 'chips': [dict(file=f'chip_{k + 1}.mov', start=round(a * FPS), frames=round(b * FPS) - round(a * FPS), text=f'{n} {l}') for k, (n, l, a, b) in enumerate(CHIPS)], 'burst': dict(b0=B0, b1=B1, fpi=FPI, target=TARGET, size=SIZE, items=BU['items'])},
              open(f'{OUT}/runs.json', 'w'), indent=1)
    open(f'{OUT}/{REEL}.srt', 'w').write(srt())
    if what == 'stills':
        d = f'{SCR}/st_img0064_{REEL}'; os.makedirs(d, exist_ok=True)
        for t in map(float, sys.argv[3:]):
            fr = run_frame(round(t * FPS)) if mode_at(t) != 'face' else Image.new('RGBA', (W, H), (60, 60, 60, 255))
            bg = Image.new('RGBA', (W, H), (60, 60, 60, 255)); bg.alpha_composite(fr); bg.alpha_composite(caption_frame(t)); bg.alpha_composite(title_frame(t)); bg.alpha_composite(chip_frame(t)); bg.convert('RGB').resize((540, 960)).save(f'{d}/g_{t:05.2f}.png')
        sys.exit()
    jobs = ([] if what == 'captions' else list(range(len(GFX)))) + ([] if what == 'runs' else ['cap', 'title'] + [f'chip{k}' for k in range(len(CHIPS))])
    with get_context('fork').Pool(6) as pool: print(pool.map(job, jobs))
