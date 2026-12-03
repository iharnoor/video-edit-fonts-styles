"""Camera layout, preview MP4 and FCPXML 1.14 for the "free Claude Code" reels (adapted from img0027-rpn/scripts/finish.py for a
landscape camera and three sources). One spine clip per cut piece at its REAL source in/out:
  cam   IMG_0036 (1920x1080, -180 rotation tag, FCP shows it upright): face 1.25x bottom-aligned / split under the seam (layout.py)
  p1904 IMG_1904 (1920x1080, his phone shot of the blog): covers the lower half under the split top
  memo  the voice-memo pickup (audio only) under the full-frame diagram run
Lanes: (no blur fill: open areas are black), 1 "Top" graphics runs, 2 captions, 3 "Title", 4 name cards (Mira Murati / Inkling 2 Mini), -1 bed, -2 SFX.
Usage: <venv>/python finish.py <reel> [preview|fcpxml|all]"""
import json, os, re, shutil, subprocess, sys, urllib.parse
from fractions import Fraction as Fr
from xml.sax.saxutils import quoteattr as q
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..')
sys.path.insert(0, HERE)
from cut import SRC
from layout import xform
W, H, FPS, SEAM = 1080, 1920, 24, 960
REEL = sys.argv[1] if len(sys.argv) > 1 else 'prs'
NAMES = {'prs': 'Software Factories reel: 11,000 PRs vs Amazon', 'notthis': 'Software Factories reel: what it is NOT',
         'sandbox': 'Software Factories reel: /sandbox vs a bad npm package', 'tokens': 'Software Factories reel: more tokens, lower cost'}
LUT = os.path.expanduser('~/Movies/FCP/software-factory-longform/graphics/software-factories-high-contrast.cube')   # the long form's series grade (= img0045)
ED = f'{R}/edit/{REEL}'; OUT = f'{R}/renders/{REEL}'; G = os.path.expanduser('~/Movies/FCP/software-factory-reels')
GR = f'{G}/{REEL}'
SCR = os.path.expanduser(f'~/.cache/fast-rpn/sfr_{REEL}')
pieces = json.load(open(f'{ED}/pieces.json')); faces = json.load(open(f'{ED}/faces.json')); RJ = json.load(open(f'{OUT}/runs.json'))
FILES = {'preview': f'{REEL}_preview.mp4', 'fcpxml': f'{REEL}.fcpxml', 'srt': f'{REEL}.srt'}


def segments():
    segs, off = [], 0
    for k, p in enumerate(pieces):
        L = xform(p['mode'], faces[k], p['src'])
        segs.append(dict(piece=k, src=p['src'], offset=off, start=p['f0'], dur=p['frames'], run=p['mode'], L=L)); off += p['frames']
    return segs


def fill_mov(s):
    """blurred, darker copy of the camera covering the region the framed clip leaves open (face: the band above his head;
    split: the strip under the seam). ProRes 4444 alpha on lane -3, under the camera, so no strip is ever black."""
    p = f'{OUT}/blurfill_{s["piece"]:02d}.mov'
    if os.path.exists(p): return p
    y0 = SEAM if s['run'] == 'split' else 0; hh = H - y0
    sc = max(W / 1920, hh / 1080); sw, sh = round(1920 * sc / 2) * 2, round(1080 * sc / 2) * 2
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f"{s['start'] / FPS:.4f}", '-i', SRC[s['src']], '-filter_complex',
                    f"[0:v]fps=30,setpts=PTS-STARTPTS,scale={sw}:{sh},crop={W}:{hh},gblur=sigma=40,eq=brightness=-0.12:saturation=0.8,format=rgba[f];"
                    f"color=black@0.0:s={W}x{H}:r=30,format=rgba[bg];[bg][f]overlay=0:{y0}:shortest=1",
                    '-frames:v', str(s['dur']), '-an', '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', p], check=True)
    return p


def preview():
    segs = segments(); d = f'{SCR}/base'; os.makedirs(d, exist_ok=True); parts = []
    for i, s in enumerate(segs):
        L = s['L']; out = f'{d}/s{i:02d}.mp4'; parts.append(out); n = s['dur']
        if L['mode'] == 'full':
            cmd = ['-f', 'lavfi', '-i', f'color=black:s={W}x{H}:r={FPS}']
        else:
            sw, sh = round(1920 * L['s'] / 2) * 2, round(1080 * L['s'] / 2) * 2
            ins = ['-ss', f"{s['start'] / FPS:.4f}", '-i', SRC[s['src']]]; pre = ''; last = 'bg'
            if False and L['fill']:   # no blurred backdrop: open areas stay black (Harnoor, Nov 27)
                ins += ['-i', fill_mov(s)]; pre = '[bg][1:v]overlay=0:0:shortest=1[bb];'; last = 'bb'
            cmd = [*ins, '-filter_complex', f"[0:v]fps={FPS},setpts=PTS-STARTPTS,lut3d='{LUT}',scale={sw}:{sh}:flags=lanczos,setsar=1[c];color=black:s={W}x{H}:r={FPS}[bg];"
                   f"{pre}[{last}][c]overlay={round(L['ox'])}:{round(L['oy'])}:shortest=1,format=yuv420p"]
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *cmd, '-frames:v', str(n), '-an', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-bf', '0', '-crf', '16', '-preset', 'veryfast', out], check=True)
    open(f'{d}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{d}/list.txt', '-c', 'copy', f'{d}/base.mp4'], check=True)
    ins = ['-i', f'{d}/base.mp4']; fc = []; last = '0:v'
    lay = [(a, f'{OUT}/{fn}') for m, a, b, fn in RJ['gfx']] + [(0, f'{OUT}/captions.mov'), (0, f'{OUT}/title.mov')]
    for c in RJ.get('cards', []): lay.append((c['start'], f"{OUT}/{c['file']}"))
    for k, (a, path) in enumerate(lay):
        ins += ['-i', path]
        fc.append(f'[{k + 1}:v]format=yuva444p,setpts=PTS-STARTPTS+{a}/({FPS}*TB)[g{k}];[{last}][g{k}]overlay=eof_action=pass:repeatlast=0[v{k}]'); last = f'v{k}'
    ins += ['-i', f'{OUT}/mix.wav']; fc.append(f'[{last}]format=yuv420p[vout]')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', f'{len(lay) + 1}:a',
                    '-frames:v', str(RJ['total_frames']), '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '256k',
                    '-movflags', '+faststart', f"{OUT}/{FILES['preview']}"], check=True)


def probe(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,sample_rate,channels', '-of', 'json', p],
                                  capture_output=True, text=True).stdout)
    return float(j['format']['duration']), next((s for s in j['streams'] if s['codec_type'] == 'audio'), None), any(s['codec_type'] == 'video' for s in j['streams'])


def fcpxml():
    os.makedirs(GR, exist_ok=True); AU = json.load(open(f'{OUT}/audio.json'))
    gfx = [g[3] for g in RJ['gfx']]
    for f in gfx + ['captions.mov', 'title.mov', FILES['preview']] + [c['file'] for c in RJ.get('cards', [])]: shutil.copy2(f'{OUT}/{f}', GR)
    shutil.copy2(f'{OUT}/{REEL}.srt', f"{GR}/{FILES['srt']}")
    T = lambda f: f'{f}/{FPS}s' if f else '0s'; fr = lambda s: round(s * FPS)
    assets, ids = [], {}

    def asset(key, path, name=None, fmt='r3'):
        if key in ids: return ids[key]
        rid = f'r{len(ids) + 4}'; d, a, v = probe(path); ids[key] = rid
        at = f'id="{rid}" name={q(name or key)} start="0s" duration="{round(d * 48000)}/48000s"'
        if v: at += f' hasVideo="1" format="{fmt}"'
        if a: at += f' hasAudio="1" audioSources="1" audioChannels="{a["channels"]}" audioRate="{a["sample_rate"]}"'
        assets.append(f'    <asset {at}>\n      <media-rep kind="original-media" src={q("file://" + urllib.parse.quote(path))}/>\n    </asset>')
        return rid

    srcid = {'cam': asset('IMG_0059', SRC['cam'], fmt='r2')}
    segs = segments(); spine = [dict(s, children=[]) for s in segs]
    total = RJ['total_frames']; assert sum(s['dur'] for s in segs) == total

    def attach(t, fn):
        for p in spine:
            if p['offset'] <= t < p['offset'] + p['dur'] or p is spine[-1]:
                p['children'].append(fn(p['start'] + (t - p['offset']))); return

    for k, (m, a, b, fn) in enumerate(RJ['gfx']):
        nm = f"Top {k + 1:02d} ({'burst' if m == 'full' and a == RJ['burst']['b0'] else m})"; rid = asset(f'{REEL} {fn}', f'{GR}/{fn}')
        attach(a, lambda l, rid=rid, nm=nm, n=b - a: f'<video ref="{rid}" lane="1" name="{nm}" offset="{T(l)}" start="0s" duration="{T(n)}"/>')
    ti = RJ['title']; tid = asset(f'{REEL} title', f'{GR}/title.mov', 'Title')
    attach(ti['start'], lambda l, n=ti['frames']: f'<video ref="{tid}" lane="3" name={q("Title: " + ti["text"])} role="Title" offset="{T(l)}" start="0s" duration="{T(n)}"/>')
    for c in RJ.get('cards', []):
        lid = asset(f"{REEL} {c['file']}", f"{GR}/{c['file']}", 'Name card')
        attach(c['start'], lambda l, c=c, lid=lid: f'<video ref="{lid}" lane="{c["lane"]}" name={q("Name card: " + c["text"])} role="Title" offset="{T(l)}" start="0s" duration="{T(c["frames"])}"/>')
    cap = asset(f'{REEL} captions', f'{GR}/captions.mov', 'Captions')
    for p in spine:
        p['children'].append(f'<video ref="{cap}" lane="2" name="captions" offset="{T(p["start"])}" start="{T(p["offset"])}" duration="{T(p["dur"])}"/>')
    bed = AU['bed']; mus = asset('music', bed['file'], os.path.basename(bed['file']).rsplit('.', 1)[0])
    attach(0, lambda l: (f'<asset-clip ref="{mus}" lane="-1" name="music bed" offset="{T(l)}" start="{T(fr(bed["src"]))}" duration="{T(total)}" audioRole="music">'
                         f'<adjust-volume amount="{bed["gain"]}dB"><param name="amount"><fadeIn type="easeIn" duration="{T(2)}"/>'
                         f'<fadeOut type="easeOut" duration="{T(24)}"/></param></adjust-volume></asset-clip>'))
    for s in AU['sfx']:
        rid = asset('sfx ' + os.path.basename(s['file']), s['file'], 'sfx ' + s['name'])
        attach(fr(s['start']), lambda l, rid=rid, s=s: f'<asset-clip ref="{rid}" lane="-2" name="sfx {s["name"]}" offset="{T(l)}" start="0s" '
               f'duration="{T(max(2, round(s["len"] * FPS)))}" audioRole="effects"><adjust-volume amount="{s["gain"]}dB"/></asset-clip>')
    for p in spine:
        if False and p['L']['fill']:   # no blur-fill lane: open areas stay black (Harnoor, Nov 27)
            fp = fill_mov(p); shutil.copy2(fp, GR); rid = asset(f'{REEL} blurfill_{p["piece"]:02d}', f'{GR}/{os.path.basename(fp)}', 'blur fill')
            p['children'].insert(0, f'<video ref="{rid}" lane="-3" name="blur fill (open strip)" offset="{T(p["start"])}" start="0s" duration="{T(p["dur"])}"/>')
    clips = []
    for i, p in enumerate(spine):
        inner = ''.join('\n            ' + c for c in p['children']); L = p['L']; g = AU['source_gain_db'][p['src']]
        nm = 'IMG_0059' + f" {i + 1:02d} ({p['run']})"
        tf = '' if L['mode'] == 'full' else (f'\n            <adjust-conform type="fit"/>\n            <adjust-transform position="{L["fcp_pos"][0]} {L["fcp_pos"][1]}" scale="{L["fcp_scale"]} {L["fcp_scale"]}"/>')
        clips.append(f'          <asset-clip ref="{srcid[p["src"]]}" name={q(nm)} offset="{T(p["offset"])}" start="{T(p["start"])}" duration="{T(p["dur"])}" '
                     f'tcFormat="NDF" audioRole="dialogue">{tf}\n            <adjust-volume amount="{g}dB"/>{inner}\n          </asset-clip>')
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.14">
  <resources>
    <format id="r2" name="FFVideoFormat1080p24" frameDuration="1/{FPS}s" width="1920" height="1080" colorSpace="1-1-1 (Rec. 709)"/>
    <format id="r3" name="FFVideoFormat1080x1920p24" frameDuration="1/{FPS}s" width="1080" height="1920" colorSpace="1-1-1 (Rec. 709)"/>
{chr(10).join(assets)}
  </resources>
  <library>
    <event name="Software Factories reels (RPN pixel)">
      <project name={q(NAMES[REEL] + ' (RPN pixel)')}>
        <sequence format="r3" duration="{T(total)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k">
          <spine>
{chr(10).join(clips)}
          </spine>
        </sequence>
      </project>
    </event>
  </library>
</fcpxml>
'''
    bad = [v for v in re.findall(r' (?:offset|start|duration)="([^"]+)"', xml) if v.endswith(f'/{FPS}s') and (Fr(v.rstrip('s')) * FPS).denominator != 1]
    bad += [v for v in re.findall(r' (?:offset|start)="([^"]+)"', xml) if (Fr(v.rstrip('s')) * FPS).denominator != 1]
    if bad: sys.exit(f'off-grid: {bad[:8]}')
    os.makedirs(f'{R}/fcp', exist_ok=True)
    for o in (f"{R}/fcp/{FILES['fcpxml']}", f"{GR}/{FILES['fcpxml']}"): open(o, 'w').write(xml)
    json.dump(segs, open(f'{ED}/segments.json', 'w'), indent=1)
    print(REEL, 'fcpxml', total / FPS, 's,', len(spine), 'spine clips')


if __name__ == '__main__':
    w = sys.argv[2] if len(sys.argv) > 2 else 'all'
    if w in ('preview', 'all'): preview()
    if w in ('fcpxml', 'all'): fcpxml()
