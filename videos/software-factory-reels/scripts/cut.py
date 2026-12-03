"""Cuts for the four "free Claude Code" reels (from Harnoor's live long form). Ranges are word indices (inclusive) into the
AssemblyAI word lists edit/<src>_words.json. Sources: cam = IMG_0036 (camera), p1904 = IMG_1904 (his phone pickup of the
Inkling 2 Mini blog, no face), memo = the voice-memo pickup that replaces the "reusing parameters" line.
Words always finish (repo rule): end >= word end + 120 ms, then on to the next 100 ms quiet point; start = last quiet
point before the onset. Pauses > 0.30 s inside a range are closed. Frames: start DOWN, end UP on the 1/30 s grid.
Writes edit/<reel>/pieces.json + out_words.json. Usage: python3 cut.py [reel ...]"""
import json, math, os, re, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..')
FPS, HOP, GAP = 24, 0.01, 0.30
SRC = {'cam': os.path.expanduser('~/Downloads/soft factory/IMG_0059.MOV')}
_D = os.path.expanduser('~/Downloads/soft factory')
SCREEN = next(f'{_D}/{f}' for f in os.listdir(_D) if f.startswith('Screen Recording 2026-11-29'))   # narrow no-break space before "PM"
WAV = {'cam': f'{R}/audio/cam.wav'}
W = {k: json.load(open(f'{R}/edit/{k}_words.json')) for k in SRC}

# Word indices into edit/cam_words.json (AssemblyAI on IMG_0059, the long form's own transcript). Camera time = source time.
REELS = {
    # 1. "Meta and Google can't merge 11,000 PRs without reading the code" vs Amazon adding sign-offs
    'prs': [
        ('cam', 872, 888, 'face'),     # If you work at Meta, Google, you cannot merge 11,000 PRs without [without,] looking at the code.
        ('cam', 975, 986, 'split'),    # on one side Amazon is increasing friction to merge code to production,
        ('cam', 987, 1016, 'split'),   # and on the other hand these influencers are saying I'm merging thousands of PRs a month without reading code ...
        ('cam', 1017, 1035, 'face'),   # Think about, these are two drastic things happening simultaneously ... categorize them well.
        ('cam', 1036, 1047, 'split'),  # So in first category, what even Anthropic talks about, we have documentation.
        ('cam', 1066, 1075, 'split'),  # They are safe. They, in most companies, go without approval.
        ('cam', 1098, 1103, 'split'),  # This is where software factories are.
        ('cam', 1235, 1258, 'split'),  # which are dangerous, still dangerous on a scale of 4 to 5, which you would not merge without 1 or 2 human reviews.
        ('cam', 1259, 1267, 'face'),   # That's where software factories are not 100% there yet.
    ],
    # 2. what a software factory is NOT (opens on the long form's own hook)
    'notthis': [
        ('cam', 12, 26, 'face'),       # everyone is creating their software factories, but no one really knows what are software factories.
        ('cam', 186, 205, 'split'),    # It's not just making your coding agent write code and push to GitHub. That is not software factory, my friends.
        ('cam', 206, 223, 'split'),    # And hype got created when a lot of influencers started saying, hey, here's my software factory, download it.
        ('cam', 246, 255, 'split'),    # People sharing, use this software factory, use that software factory.
        ('cam', 83, 89, 'face'),       # It's basically a fancy term for verification.
        ('cam', 588, 622, 'split'),    # (+ And this happening in an agent.) When you start with specs ... you validate, you deploy, you learn. And repeat.
        ('cam', 693, 706, 'face'),     # guess what, how long people are running software factories for? Up to 16 hours.
    ],
    # 3. /sandbox: a bad npm package steals your API keys
    'sandbox': [
        ('cam', 2066, 2079, 'face'),   # What if someone in a package puts malicious code and gets your API keys?
        ('cam', 2716, 2752, 'split'),  # Let's say Claude accidentally downloads a malicious code ... That API key is in your environment file
        ('cam', 2761, 2773, 'face'),   # Now that hacker will get your API keys and upload in their server.
        ('cam', 2774, 2792, 'split'),  # Now what you can do with sandbox is ... sandbox only allow following URLs.
        ('cam', 2793, 2820, 'split'),  # Like npm, [like, like npm, uh,] like example.com ... only allow those. And let's say badexample.com, do not allow.
        ('cam', 2835, 2866, 'face'),   # See, sandbox is important even for cloud agents ... to prevent data leakage, you still need sandbox.
    ],
    # 4. more tokens, lower cost (Coinbase)
    'tokens': [
        ('cam', 1689, 1710, 'face'),   # Since you're verifying with tokens, does that mean people who have more Claude Code tokens have an advantage? Yes, but no.
        ('cam', 1711, 1738, 'split'),  # this is the data from Coinbase CEO. He said ... spending more tokens but our costs are going down.
        ('cam', 1739, 1781, 'split'),  # How? Because they are using cheaper models like GLM 5.2 ... not just relying on the most expensive models out there.
        ('cam', 1782, 1789, 'face'),   # Similarly, you could have a good routing engine.
        ('cam', 1813, 1818, 'face'),   # You can build your own engine.
        ('cam', 1847, 1871, 'face'),   # Let's say you're just verifying login, a cheaper model like Claude Haiku or GLM 5.2 could do it rather than everything on Claude Opus 5.5.
    ],
}
END_AT = {}
START_AT = {}
SKIP = {'cam': {883, 1255, 2795, 2796, 2797, 2798, 2858}}
# 883 "without," stutter; 1076-77 "without approval" repeat (range ends at 1075); 1255 "2," stutter; 2795-98 "like, like npm, uh,"; 2858 "to," stutter.
# Never used: 2753-2760 (AssemblyAI credits aside: his employer), 1790-1812 / 1829-1846 ("Groqbot" / "Groqboard" routing providers, cut in the long form).


def env(src):
    w = wave.open(WAV[src]); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    n = int(sr * HOP); x = x[:len(x) // n * n].reshape(-1, n)
    return 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-6)


ENV = {k: env(k) for k in WAV}
floor_at = lambda s, t: np.percentile(ENV[s][max(0, int(t / HOP) - 300):int(t / HOP) + 300], 8)
quiet = lambda s, t, thr: ENV[s][int(round(t / HOP)):int(round(t / HOP)) + 10].max() <= thr + 4


def end_of(s, i1):
    ws = W[s]; e = ws[i1]['e']; fl = floor_at(s, e); thr = fl + 4; t = e + 0.12
    k = int(e / HOP); seen_dip = False
    for j in range(k, min(k + 50, len(ENV[s]))):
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
            if i in SKIP[s]: continue
            if ws[i]['s'] - ws[cur[-1] if cur else i - 1]['e'] > GAP or (cur and cur[-1] != i - 1): groups.append(cur); cur = []
            cur.append(i)
        groups.append(cur)
        merged = [groups[0]]
        for g in groups[1:]:
            e, note = end_of(s, merged[-1][-1]); st = start_of(s, g[0])
            if g[0] == merged[-1][-1] + 1 and st - e < 0.15: merged[-1] = merged[-1] + g
            else: merged.append(g)
        for g in merged:
            i0, i1 = g[0], g[-1]
            st = START_AT.get((s, i0), start_of(s, i0)); e, note = end_of(s, i1)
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
    out_words = []
    for p in pieces:
        for i in range(p['w0'], p['w1'] + 1):
            if i in SKIP[p['src']]: continue
            w = W[p['src']][i]; d = p['out0'] - p['in']
            out_words.append(dict(w=w['w'], s=round(w['s'] + d, 3), e=round(min(w['e'], p['out']) + d, 3), src=p['src'], i=i))
    os.makedirs(f'{R}/edit/{name}', exist_ok=True)
    json.dump(pieces, open(f'{R}/edit/{name}/pieces.json', 'w'), indent=1)
    json.dump(out_words, open(f'{R}/edit/{name}/out_words.json', 'w'), indent=1)
    print(f'\n{name}: {len(pieces)} pieces, {tl / FPS:.2f} s')
    for p in pieces:
        w = W[p['src']][p['w1']]; tail = p['out'] - w['e']; s = p['src']
        word = re.sub(r'[^a-z0-9]', '', w['w'].lower())
        flag = ' <-- CHECK' if (tail < 0.12 and p['note'] not in ('contig', 'valley')) else ''
        txt = ' '.join(W[s][i]['w'] for i in range(p['w0'], p['w1'] + 1) if i not in SKIP[s])
        print(f"  {p['mode']:5} out {p['out0']:6.2f} {s:5} {p['in']:7.3f}-{p['out']:7.3f} tail {tail * 1000:4.0f}ms {p['note']}{flag} | {txt[:80]}")


if __name__ == '__main__':
    for n in (sys.argv[1:] or REELS): build(n)
