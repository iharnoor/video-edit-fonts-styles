"""Layout plan: camera-time rules -> timeline segments. Screen video time = camera time + OFF (WAV xcorr 1.4138 s at 100 s ->
1.4058 s at 1200 s, so a linear fit, plus the screen file's audio start_time 0.0338 s). Modes: face (camera full frame), scr
(the original screen recording, punched in to a 16:9 window that drops the menu bar, Dia's toolbar/URL row and the dock),
still (a frame of the screen recording held as a PNG, used where the live screen showed a chat sidebar or a black switch).
Data scenes (HyperFrames) are their own lane and are listed in HF."""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 24
OFF = lambda cam: 1.4145 - 0.0000073 * cam + 0.0338
C = (28, 176, 3400)        # page area (source px x, y, w; h = w*9/16): menu bar, toolbar/URL row and dock fall outside
YT = (0, 60, 3456)         # fullscreen YouTube: drops the progress bar / controls row
RULES = [  # (cam_from, cam_to, crop, src override (camera-equivalent time) or None, tag, kind). Times checked on an exact-seek index (edit/idx).
    (18.2, 24.0, C, 25.0, 'AI Engineer thumbnails slide', 'scr'),
    (24.0, 61.4, C, None, 'WTF is a software factory slide', 'scr'),
    (61.5, 66.0, C, 66.5, 'Not this slide', 'scr'),
    (66.0, 87.4, C, None, 'Not this / Matt Pocock post slide', 'scr'),
    (87.5, 92.0, C, 258.2, 'ArtCraft: seventeen apps', 'still'),
    (105.0, 111.6, C, 114.0, 'ArtCraft lineup (PhotoCraft)', 'scr'),
    (112.8, 121.6, C, 132.0, 'Craft Anything', 'scr'),
    (140.4, 149.0, C, None, 'Craft Anything', 'scr'),
    (172.9, 175.0, C, 186.0, 'Craft Anything on GitHub', 'scr'),
    (186.2, 196.0, C, None, 'Craft Anything on GitHub: 45.9k stars', 'scr'),
    (196.0, 203.5, C, 204.0, 'The whole cycle slide', 'scr'),
    (203.5, 227.0, C, None, 'The whole cycle slide', 'scr'),
    (227.0, 233.4, C, 210.0, 'The whole cycle slide', 'scr'),
    (233.4, 238.4, YT, None, 'Tížková talk (YouTube)', 'scr'),
    (238.4, 252.9, C, 540.0, 'Not 1,000 agents slide', 'scr'),
    (252.9, 261.3, C, 751.0, '16 hours slide', 'still'),
    (271.7, 502.7, C, None, 'Whiteboard: hype vs reality', 'scr'),
    (502.8, 516.5, C, None, 'Build the factory slide (Zach Lloyd)', 'scr'),
    (537.4, 576.3, C, None, 'Not 1,000 agents slide', 'scr'),
    (576.3, 586.6, C, 751.0, '16 hours slide', 'still'),
    (625.8, 665.0, C, None, 'Whiteboard: two jobs', 'scr'),
    (671.4, 737.2, C, None, 'Coinbase slide', 'scr'),
    (919.3, 928.0, C, 924.0, 'Claude Code', 'still'),
    (928.0, 1021.4, C, None, 'Claude Code: initialize a factory', 'scr'),
    (1021.6, 1061.0, C, None, 'Whiteboard: agents.md', 'scr'),
    (1065.0, 1076.2, C, 1075.0, 'Best practices slide', 'still'),
    (1076.2, 1086.5, C, 1083.5, 'Claude Code: /sandbox', 'still'),
    (1086.5, 1097.0, C, 1098.0, 'npm', 'scr'),
    (1097.0, 1159.2, C, None, 'npm + sandbox rules', 'scr'),
    (1159.2, 1168.0, C, 1165.0, 'Best practices slide', 'still'),
    (1168.0, 1218.0, C, None, 'Whiteboard: /doctor', 'scr'),
    (1218.0, 1227.5, C, None, 'Slides overview', 'scr'),
    (1247.5, 1264.5, C, None, 'Goal is not full automation (Zach Lloyd)', 'scr'),
]
HF = [  # (cam_from, cam_to, scene id, label) full-frame data scenes on their own lane
    (586.6, 598.4, 'valid', 'Data · validation share 40% → 80%'),
    (1263.7, 1270.2, 'prs', 'Data · 11,000 PRs a month vs 10 a day'),
    (1270.4, 1289.8, 'triage', 'Data · triage P1–P5'),
]
def build():
    P = json.load(open(f'{R}/edit/pieces.json'))
    segs = []
    for p in P:
        a, b = p['in'], p['out']
        cuts = {a, b}
        for r in RULES:
            for t in (round(r[0]*FPS), round(r[1]*FPS)):
                if a < t < b: cuts.add(t)
        cuts = sorted(cuts)
        for s, e in zip(cuts, cuts[1:]):
            mid = (s+e)/2/FPS; m = dict(mode='face')
            for r in RULES:
                if r[0] <= mid < r[1]:
                    src0 = (r[3] + (s/FPS - r[0])) if r[3] is not None else s/FPS
                    m = dict(mode=r[5], crop=r[2], tag=r[4], scr_in_s=round(src0 + OFF(src0), 4))
                    if r[5] == 'still': m['still_src'] = round(r[3] + OFF(r[3]), 4)
            segs.append(dict(tl=p['tl']+s-a, cam_in=s, dur=e-s, **m))
    json.dump(segs, open(f'{R}/edit/segments.json', 'w'), indent=1)
    return segs
if __name__ == '__main__':
    S = build(); tot = sum(s['dur'] for s in S)
    sc = sum(s['dur'] for s in S if s['mode'] != 'face')
    print(len(S), 'segments', tot/FPS, 's; screen share', round(100*sc/tot), '%')
