"""Cuts for the IMG_0049/0050 reel (RPN pixel variant, Software Factories part 6). Ranges are word indices (inclusive) into
edit/transcript.json (AssemblyAI).
Words always finish (repo rule): end >= word end + 120 ms, then on to the next 100 ms quiet point; start = last quiet
point before the onset. Pauses > 0.30 s inside a range are cut where the audio really has one. Frames: start DOWN, end UP
on the 1/30 s grid. Writes edit/<reel>/pieces.json + out_words.json. Usage: python3 cut.py [reel ...]"""
import json, math, os, re, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..')
FPS, HOP, GAP = 30, 0.01, 0.30
G = '/Users/harnoor/Movies/FCP/sf-0049-0050'
SRC = {'a': f'{G}/IMG_0049_clean.MOV', 'b': f'{G}/IMG_0050_clean.MOV'}   # lossless remuxes (video + audio only) of ~/Downloads/software factory/IMG_0049/0050.MOV
WAV = {'a': (f'{R}/audio/src16k_0049.wav', 0.0), 'b': (f'{R}/audio/src16k_0050.wav', 0.0)}
W = {'a': json.load(open(f'{R}/edit/transcript_0049.json'))['words'], 'b': json.load(open(f'{R}/edit/transcript_0050.json'))['words']}

# mode: split = screen recording on top, face below; face = full face. a = IMG_0049 (story take), b = IMG_0050 (what's special take).
H = ('a', 28, 67, 'face')       # "do you still remember this guy who actually open-sourced the entire Adobe Suite, Photoshop, Premiere Pro? This guy is back with his software factory and open-sourcing that as well. Welcome to part 6 of building your own software factory."  (laptop in hand: object beat, full face; burst on "software factory")
C = ('a', 68, 139, 'split')     # "This guy used the reverse engineering harness which he built himself. He calls it Craft Anything. What it does ... then the verification passes."  (79-87 stumbles skipped)
T = ('a', 140, 149, 'face')     # "So software factory is a fancy term for verification loops."  (thesis: full face)
RE = ('b', 112, 124, 'split')   # "the same software factory was used to reverse engineer Adobe Photoshop, Adobe Reader."
QI = ('b', 125, 134, 'face')    # "I in fact Quit using Photoshop, started using his Photoshop,"
QH = ('b', 128, 134, 'face')    # hook cut: "Quit using Photoshop, started using his Photoshop,"
RU = ('b', 135, 147, 'split')   # "and it works like magic and lighter weight and in Rust programming language."
CP = ('b', 73, 103, 'split')    # "If you don't want to use his software factory directly from GitHub, you can copy the code in your repo and learn from how he reverse engineers anything and implement there."
CTA = ('a', 172, 182, 'face')   # "Comment down and I'll send you the link in your DM."
# Dropped: count-ins and retakes; "now his software factory has 50,000+ stars" (both takes: the repo has 45.6k, see project.md); "what's special ... Number 1, it's the verification loops" (repeats the thesis).
REELS = {
    'a': [H, C, T, RE, QI, RU, CP, CTA],          # hook-first: story order (who he is -> how it works -> thesis -> proof -> his switch -> how to use it)
    'b': [QH, RU, H, C, T, RE, CP, CTA],          # payoff-first: opens on "Quit using Photoshop ..." then the story
}
END_AT = {}
START_AT = {}
SKIP = {('a', i) for i in range(79, 88)}   # "He called- he calls- he calls it Craft Anything." (kept the clean "He calls it Craft Anything.")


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
            if (s, i) in SKIP: continue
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
            st = START_AT.get((s, i0), (W[s][i0]['s'] - 0.03) if not pieces else start_of(s, i0)); e, note = end_of(s, i1)   # opening piece: start on the first word (Harnoor trimmed 0.2 s of lead-in, IMG_0049/0050)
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
            if (p['src'], i) in SKIP: continue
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
