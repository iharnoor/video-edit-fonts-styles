"""Cut list for IMG_0059 by ASR word index (edit/cam_tx.json). Each range keeps whole words: a piece ends >= 120 ms past the
last word end, then runs on to the next quiet point; it starts at the last quiet point before the first onset. Inner pauses
> 0.8 s inside a range are closed (each side keeps its pads). Writes edit/pieces.json on the 1/24 s grid (camera is 24p)."""
import json, wave, numpy as np, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 24
W = json.load(open(f'{R}/edit/cam_tx.json'))['words']
w = wave.open(f'{R}/audio/cam16k.wav'); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
HOP = 160; env = np.sqrt((a[:len(a)//HOP*HOP].reshape(-1, HOP)**2).mean(1)); db = 20*np.log10(env+1)
floor = np.percentile(db, 8); QUIET = floor + 8
def quiet_after(t, limit):
    i = int(t*100); lim = int(limit*100)
    while i < lim:
        if db[i:i+10].max() < QUIET: return i/100 + 0.03
        i += 1
    return limit
def quiet_before(t, limit):
    i = int(t*100); lim = int(limit*100)
    while i > lim:
        if db[i-8:i].max() < QUIET: return i/100 - 0.03
        i -= 1
    return limit
# (first word, last word) ranges, in order. Comments say what was dropped between them.
RANGES = [
 (12, 75),        # hook (from the second "1, 2, 3 and go")
 (76, 95), (102, 172),          # drop "like when you write ship code" restart
 (173, 266),      # what it's not -> "it's called Art Crafter Guy,"  | DROP 267-277 "open sourced Adobe Photoshop, Premiere, 17 apps" (wrong)
 (290, 309),      # "I literally have his app called PhotoCraft ..."
 (315, 338),      # "sharing his software factory ... Craft Anything. I'm gonna show you, here it is."
 (382, 383), (386, 402),        # "Craft Anything, [which, okay,] which you can use to ..."
                  # DROP 403-469: "50,000 people", "million-plus developers a day" (unverified)
 (470, 476),      # "And his software factory is open source."
 (520, 538),      # "and if you check ... 45,000 stars. So software factory is actually big."
 (539, 569),      # "So let me break it down further ... verification loops."  | drop "It's a cycle where ... uh, one, it" restart
 (588, 682),      # cycle + Tereza's visual
 (692, 706),      # "and guess what, how long people are running software factories for? Up to 16 hours."
 (710, 843),      # hype vs reality
 (853, 960), (971, 1139), (1141, 1358),   # drop "the hype, that's, that's why..."; first Amazon restart; "into," restart; "moving on to the test"
 (1367, 1403), (1416, 1424),    # production; drop "Uh, I'm going to write it down here"; "This could be billing" (drop the unverified Anthropic double-charge story)
 (1440, 1524),    # sub agents + 40/60 + prediction | DROP the Rust aside 1525-1547
 (1562, 1672),    # two jobs
 (1684, 1789),    # tokens: "now here's the big question" ... "good routing engine." | drop "Groqbot" provider line (name not verified)
 (1813, 1828),    # "You can build your own engine. A lot of companies are building their own routing engine,"
 (1847, 1871),    # Haiku / GLM 5.2 / Opus 5.5
                  # DROP 1872-2264: the slide aside, the first pass on sandbox/doctor (said again, with the demo, at 1065 s), step restarts
 (2265, 2292), (2295, 2452),    # steps 1-3 (drop "clear, let's")
 (2509, 2567), (2572, 2614),    # "This is the prompt I type ..." + agents.md (drop "One for, let's say," restart)
 (2625, 2792), (2799, 2856),    # guidelines + sandbox (drop "Like npm, like, like npm, uh,")
 (2857, 3034),    # doctor ... "making sure things are verifiable"
 (3061, 3308),    # "but remember, you're not at a phase of full automation" ... triage
 (3375, 3428),    # Riemann line (clean take) + "you need higher level skills ..."
 (3472, 3516),    # "the next code will be written by Claude Code, Codex ..."
 (3309, 3321),    # "So that'll be it for today. I hope this video helps you out."
 (3522, 3537),    # "Thank you so much for watching ... Goodbye."
]
pieces = []
for si, (i0, i1) in enumerate(RANGES):
    ws = W[i0:i1+1]
    runs = [[ws[0]]]
    for p, q in zip(ws, ws[1:]):
        if (q['start']-p['end'])/1000 > 0.8: runs.append([q])
        else: runs[-1].append(q)
    for r in runs:
        st, en = r[0]['start']/1000, r[-1]['end']/1000
        k0 = W.index(r[0]); k1 = W.index(r[-1])
        prev_end = W[k0-1]['end']/1000 if k0 > 0 else 0
        next_st = W[k1+1]['start']/1000 if k1+1 < len(W) else 1397.5
        i_ = quiet_before(st-0.02, max(prev_end+0.04, st-0.45))
        o_ = quiet_after(en+0.12, max(en+0.12, min(next_st-0.04, en+0.6))); o_ = max(o_, en+0.12)
        pieces.append({'seg': si, 'in': i_, 'out': o_, 'w0': k0, 'w1': k1, 'text': ' '.join(x['text'] for x in r)})
M = []
for p in pieces:   # contiguous words across two ranges: one piece
    if M and p['w0'] == M[-1]['w1'] + 1 and p['in'] < M[-1]['out'] + 0.3:
        M[-1].update(out=p['out'], w1=p['w1'], text=M[-1]['text'] + ' ' + p['text'])
    else: M.append(p)
pieces = M
tl = 0
for p in pieces:
    p['in'] = round(p['in']*FPS); p['out'] = round(p['out']*FPS)
    p['tl'] = tl; tl += p['out']-p['in']
    p['in_s'] = p['in']/FPS; p['out_s'] = p['out']/FPS; p['tl_s'] = p['tl']/FPS
# overlap check (only within source order)
for a_, b_ in zip(pieces, pieces[1:]):
    if a_['in'] < b_['in'] < a_['out']: print('OVERLAP', a_['text'][-30:], '|', b_['text'][:30])
json.dump(pieces, open(f'{R}/edit/pieces.json', 'w'), indent=1)
print(len(pieces), 'pieces, runtime', round(tl/FPS, 2), 's =', f'{int(tl/FPS//60)}:{tl/FPS%60:05.2f}')
