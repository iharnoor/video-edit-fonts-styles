"""Cuts for the IMG_0064 reel (RPN pixel, inference guys just repackaging?, cold open from Nikhil Kamath WTF is AI). Ranges are word indices (inclusive) into
edit/transcript.json (AssemblyAI).
Words always finish (repo rule): end >= word end + 120 ms, then on to the next 100 ms quiet point; start = last quiet
point before the onset. Pauses > 0.30 s inside a range are cut where the audio really has one. Frames: start DOWN, end UP
on the 1/30 s grid. Writes edit/<reel>/pieces.json + out_words.json. Usage: python3 cut.py [reel ...]"""
import json, math, os, re, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..')
FPS, HOP, GAP = 30, 0.01, 0.30
SRC = {'cam': '/Users/harnoor/Movies/FCP/img0064-rpn-graphics/IMG_0064_clean.MOV'}   # lossless remux of ~/Downloads/IMG_0064.MOV: video + audio only
WAV = {'cam': (f'{R}/audio/src16k.wav', 0.0)}
W = {'cam': json.load(open(f'{R}/edit/transcript.json'))['words']}

# mode: split = graphic on top, face below; full = full-screen graphic (camera hidden); face = full face
LAYERS = [
    ('cam', 38, 67, 'face'),     # "Number 1, GPU utilization. If you have ever downloaded open source model on your MacBook or computer, you will see RAM is always full. That's the challenge."  (chip 01)
    ('cam', 68, 87, 'face'),     # "You have to figure out how to utilize compute for not just memory, which is full, but for actual mathematics."
    ('cam', 103, 108, 'face'),   # "Number 2, caching, especially KV caching."  (chip 02; the two earlier "Number 2, KV cache" takes dropped)
    ('cam', 113, 140, 'split'),  # "let's say conversation in your chat is getting longer. Bigger the cache. How to figure out that the cache is not taking the entire memory? That's another challenge."  (vLLM PagedAttention post)
    ('cam', 181, 185, 'face'),   # "number 3, latency and throughput."  (chip 03; cleanest of six takes)
    ('cam', 206, 219, 'face'),   # "Think about 5 customers are sending similar tasks, similar questions. You could batch it"
    ('cam', 230, 243, 'face'),   # "But the challenge is adding delay for your customers."  ("and do the compute one time and send the answers" + "you are saving tokens, but" cut: batching shares GPU passes, it doesn't reuse one answer or save tokens)
    ('cam', 244, 269, 'face'),   # "So you have to rotate the knob- how to handle batching, latency, and at the same time thinking about investors, how to keep cash flow positive."
]
# Harnoor (Nov 30): keep "inference engineering, which is another hot field right now" in every version; it's the title.
REELS = {
    # A, claim first, hot field as the payoff: Nikhil's question -> "Absolutely wrong, it seems easy..." -> 3 layers ->
    # "so that's why downloading models is the easy part, but inference engineering, which is another hot field right now, is the tough part." -> CTA (no $500K line)
    'a': [('cam', 6, 37, 'face'),     # "Absolutely wrong. It seems easy that buy a bunch of GPUs ... start selling. The truth is there's layers of things you have to do."  (burst on "GPUs")
          *LAYERS,
          ('cam', 314, 336, 'split'),  # takeaway with the hot-field line (own chart: same GPU, 13.5x)
          ('cam', 337, 348, 'face')],  # "Send it to a friend who wants to become an inference engineer."  (CTA, end)
    # B, hot field first: Nikhil's question -> "Absolutely wrong." -> "Downloading models is the easy part, but inference engineering,
    # which is another hot field right now, is the tough part." -> "Companies are paying 500K for inference engineers." -> "It seems easy..." -> 3 layers -> CTA
    'b': [('cam', 367, 368, 'face'),  # "Absolutely wrong."
          ('cam', 317, 336, 'split'), # hot-field line (own chart)
          ('cam', 375, 381, 'face'),  # "Companies are paying 500K for inference engineers."
          ('cam', 8, 37, 'face'),     # "It seems easy that buy a bunch of GPUs ... layers of things you have to do."  (burst on "GPUs")
          *LAYERS,
          ('cam', 337, 348, 'face')],
}
END_AT = {('cam', 368): 163.63}   # "wrong." runs straight into "That's" (its vowel from 163.64, the s at 163.84): cut in the 163.62 dip
START_AT = {}
SKIP = {42, 43, 44, 234, 235, 236, 237, 238}   # "Think about it." after "GPU utilization"; "you are saving tokens, but"


def env(src):
    path, off = WAV[src]; w = wave.open(path); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    n = int(sr * HOP); x = x[:len(x) // n * n].reshape(-1, n)
    e = 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-6)
    return e[int(round(off / HOP)):]


ENV = {k: env(k) for k in WAV}
floor_at = lambda s, t: np.percentile(ENV[s][max(0, int(t / HOP) - 300):int(t / HOP) + 300], 8)
quiet = lambda s, t, thr: ENV[s][int(round(t / HOP)):int(round(t / HOP)) + 10].max() <= thr + 4


def end_of(s, i1):
    """>= 120 ms past the word, then on to a 100 ms quiet point. ASR onsets of the next word are often early, so the scan
    runs up to 0.5 s and stops only at a real onset (energy back above floor + 20 dB after a dip). If no quiet point
    comes first (run-on speech), cut in the energy valley between the two words."""
    ws = W[s]; e = ws[i1]['e']; fl = floor_at(s, e); thr = fl + 4; t = e + 0.12
    k = int(e / HOP); seen_dip = False
    for j in range(k, k + 50):
        v = ENV[s][j] - fl
        if v < 12: seen_dip = True
        if seen_dip and v > 20: onset = j * HOP; break
    else: onset = e + 0.5
    lim = max(onset - 0.03, e + 0.12)
    while t < lim and not quiet(s, t, thr): t += HOP
    if t < lim: return min(t + 0.02, lim), ''
    a, b = int((e - 0.05) / HOP), int(max(onset, e + 0.08) / HOP)
    return (a + int(np.argmin(ENV[s][a:b]))) * HOP, 'valley'


def start_of(s, i0):
    ws = W[s]; st = ws[i0]['s']; prv = ws[i0 - 1]['e'] if i0 > 0 else 0
    thr = floor_at(s, st) + 4; lo = max(st - 0.20, prv + 0.03); t = st - 0.04
    while t > lo and not quiet(s, t - 0.10, thr): t -= HOP
    return max(t, lo) if lo < st - 0.04 else st - 0.03


def build(name):
    pieces = []
    for k, (s, a, b, mode) in enumerate(REELS[name]):
        ws = W[s]; groups, cur = [], [a]
        for i in range(a + 1, b + 1):
            if i in SKIP: continue
            if ws[i]['s'] - ws[cur[-1] if cur else i - 1]['e'] > GAP or (cur and cur[-1] != i - 1): groups.append(cur); cur = []
            cur.append(i)
        groups.append(cur)
        merged = [groups[0]]
        for g in groups[1:]:
            e, note = end_of(s, merged[-1][-1]); st = start_of(s, g[0])
            if g[0] == merged[-1][-1] + 1 and (note == 'no-quiet' or st - e < 0.15): merged[-1] = merged[-1] + g
            else: merged.append(g)
        for g in merged:
            i0, i1 = g[0], g[-1]
            st = START_AT.get((s, i0), (W[s][i0]['s'] - 0.03) if not pieces else start_of(s, i0)); e, note = end_of(s, i1)   # opening piece: start on the first word (Harnoor trimmed 0.2 s of lead-in, IMG_0064)
            if (s, i1) in END_AT: e, note = END_AT[(s, i1)], 'wave-fixed'
            pieces.append(dict(src=s, w0=i0, w1=i1, s=st, e=e, note=note, mode=mode, rng=k))
    for a_, b_ in zip(pieces, pieces[1:]):     # contiguous source across a layout change: one shared boundary, no overlap
        if a_['src'] == b_['src'] and b_['w0'] == a_['w1'] + 1 and a_['rng'] != b_['rng']:
            ws = W[a_['src']]; bd = max(ws[a_['w1']]['e'] + 0.02, min(b_['s'], (ws[a_['w1']]['e'] + ws[b_['w0']]['s']) / 2))
            a_['e'] = b_['s'] = bd; a_['note'] = 'contig'; a_['contig'] = True; b_['after_contig'] = True
    tl = 0
    for p in pieces:
        ws = W[p['src']]; nxt = ws[p['w1'] + 1]['s'] if p['w1'] + 1 < len(ws) else 1e9
        f0, f1 = (round(p['s'] * FPS) if p.get('after_contig') else math.floor(p['s'] * FPS)), math.ceil(p['e'] * FPS)
        if p.get('contig'): f1 = round(p['e'] * FPS)
        elif f1 / FPS > nxt - 0.02 and p['note'] != 'wave-fixed': f1 = math.floor(p['e'] * FPS)
        p.update(f0=f0, f1=f1, frames=f1 - f0, out0=tl / FPS, **{'in': f0 / FPS, 'out': f1 / FPS}); tl += f1 - f0
    for a_, b_ in zip(pieces, pieces[1:]):
        if a_['src'] == b_['src']: assert not (b_['f0'] < a_['f1'] and b_['f1'] > a_['f0']), ('replays source', a_, b_)
    out_words = []
    for p in pieces:
        for i in range(p['w0'], p['w1'] + 1):
            if i in SKIP: continue
            w = W[p['src']][i]; d = p['out0'] - p['in']
            out_words.append(dict(w=w['w'], s=round(w['s'] + d, 3), e=round(min(w['e'], p['out']) + d, 3), src=p['src'], i=i))
    os.makedirs(f'{R}/edit/{name}', exist_ok=True)
    json.dump(pieces, open(f'{R}/edit/{name}/pieces.json', 'w'), indent=1)
    json.dump(out_words, open(f'{R}/edit/{name}/out_words.json', 'w'), indent=1)
    print(f'\n{name}: {len(pieces)} pieces, {tl / FPS:.2f} s')
    for p in pieces:
        w = W[p['src']][p['w1']]; tail = p['out'] - w['e']; s = p['src']
        lvl = ENV[s][int(p['out'] / HOP) - 3:int(p['out'] / HOP)].mean() - floor_at(s, w['e'])
        word = re.sub(r'[^a-z0-9]', '', w['w'].lower())
        risky = word.endswith(('t', 's', 'd', 'k', 'ch')) or any(c.isdigit() for c in word)
        flag = ' <-- CHECK' if (tail < 0.12 and p['note'] not in ('contig', 'valley')) or p['note'] == 'no-quiet' else ''
        txt = ' '.join(W[s][i]['w'] for i in range(p['w0'], p['w1'] + 1))
        print(f"  {p['mode']:5} out {p['out0']:6.2f} {s:4} {p['in']:7.3f}-{p['out']:7.3f} tail {tail * 1000:4.0f}ms env +{lvl:4.1f}dB {'risky' if risky else '     '} {p['note']}{flag} | {txt[:70]}")


if __name__ == '__main__':
    for n in (sys.argv[1:] or REELS): build(n)
