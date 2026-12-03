"""FCPXML 1.14 for the Software Factories long form (16:9, Screen Share style, 24p).
spine   : the ORIGINAL IMG_0059 (camera, -180 rotation tag that FCP honours), one asset-clip per kept piece at its real in/out,
          voice gained to -14 LUFS. Chapter markers on the spine.
lane 1  : Screen     - the ORIGINAL screen recording at its synced source time, video only, punched in with adjust-transform
                       (menu bar, Dia toolbar/URL row and dock fall outside); held frames are their own ProRes clips.
lane 2  : Privacy    - blur boxes over a teammate's name, the work repo/org and the chat title (alpha ProRes, one per screen segment)
lane 3  : Data       - HyperFrames data scenes (graphics/hf_scenes.mp4), one clip per scene
lane 3  : Corner Cam - 300x375 ultraviolet-ringed corner cam (ProRes 4444 alpha), bottom right
lane 4  : Burst      - full-frame match-cut burst on "software factories"
lane 5  : Names, lane 6 : Chapters - alpha overlays, one clip each
lane -1 : music (hook + outro), lane -2 : Ocular SFX. All times on the 1/24 s grid."""
import json, os, subprocess, sys, urllib.parse
from xml.sax.saxutils import quoteattr as qa
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{R}/scripts')
from tmap import tl as cam2tl
from plan import HF
import gfx
FPS = 24
D = os.path.expanduser('~/Movies/FCP/software-factory-longform'); G = f'{D}/graphics'
OUT = f'{D}/software_factory_longform.fcpxml'
CAM = os.path.realpath(f'{R}/assets/cam.mov'); SCR = os.path.realpath(f'{R}/assets/screen.mov')
PC = json.load(open(f'{R}/edit/pieces.json')); SG = json.load(open(f'{R}/edit/segments.json'))
CC = json.load(open(f'{R}/edit/cornercam.json')); OV = json.load(open(f'{R}/edit/overlays.json')); AU = json.load(open(f'{R}/edit/audio.json'))
BU = json.load(open(f'{R}/edit/burst.json'))
T = lambda f: f'{int(f) * 100}/2400s' if f else '0s'
fr = lambda s: int(round(s * FPS))
def probe(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,sample_rate,channels,width,height',
                                   '-of', 'json', p], capture_output=True, text=True).stdout)
    return float(j['format']['duration']), [s for s in j['streams'] if s['codec_type'] == 'audio'], [s for s in j['streams'] if s['codec_type'] == 'video']
formats = {(1920, 1080): ('r1', 'FFVideoFormat1080p24', '100/2400s')}
def fmt(w, h):
    if (w, h) not in formats: formats[(w, h)] = (f'r{len(formats) + 1}', 'FFVideoFormatRateUndefined', '1/240s' if w == 3456 else '100/2400s')
    return formats[(w, h)][0]
assets, ids = [], {}
def asset(path, name, audio_only=False):
    if path in ids: return ids[path]
    d, a, v = probe(path); rid = f'a{len(ids) + 1}'; ids[path] = (rid, d)
    attrs = f'id="{rid}" name={qa(name)} start="0s" duration="{round(d * 48000)}/48000s"'
    if v and not audio_only:
        w, h = v[0]['width'], v[0]['height']; attrs += f' hasVideo="1" format="{fmt(w, h)}"'
    if a: attrs += f' hasAudio="1" audioSources="1" audioChannels="{min(2, a[0]["channels"])}" audioRate="{a[0]["sample_rate"]}"'
    assets.append(f'    <asset {attrs}>\n      <media-rep kind="original-media" src={qa("file://" + urllib.parse.quote(path))}/>\n    </asset>')
    return ids[path]
camid = asset(CAM, 'IMG_0059')[0]; scrid = asset(SCR, 'Screen Recording 2026-11-29 at 10.56.01 PM')[0]
spine = [dict(ref=camid, offset=p['tl'], start=p['in'], dur=p['out'] - p['in'], name=f"IMG_0059 {i + 1:02d}", kids=[]) for i, p in enumerate(PC)]
TOTAL = spine[-1]['offset'] + spine[-1]['dur']
def attach(t, xml):
    for p in spine:
        if p['offset'] <= t < p['offset'] + p['dur'] or p is spine[-1]:
            p['kids'].append((t, xml(p['start'] + t - p['offset']))); return
# ---------- lane 1: screen ----------
FIT = 1080 / 2234
def scr_xform(c):
    x, y, w = c; h = w * 9 / 16; k = 1920 / w; cx, cy = x + w / 2, y + h / 2
    return f'<adjust-transform position="{-(cx - 1728) * k / 10.8:.4f} {(cy - 1117) * k / 10.8:.4f}" scale="{k / FIT:.4f} {k / FIT:.4f}"/>'
for i, s in enumerate(SG):
    if s['mode'] == 'scr':
        st = int(round(s['scr_in_s'] * FPS))   # screen source start on the 1/24 grid
        attach(s['tl'], lambda off, s=s, st=st: f'<asset-clip ref="{scrid}" lane="1" name={qa("Screen · " + s["tag"])} offset="{T(off)}" start="{T(st)}" duration="{T(s["dur"])}" srcEnable="video" videoRole="Screen">{scr_xform(s["crop"])}</asset-clip>')
    elif s['mode'] == 'still':
        rid = asset(s['file'], f'Still · {s["tag"]} {i:03d}')[0]
        attach(s['tl'], lambda off, s=s, rid=rid: f'<asset-clip ref="{rid}" lane="1" name={qa("Screen (held) · " + s["tag"])} offset="{T(off)}" start="0s" duration="{T(s["dur"])}" videoRole="Screen"/>')
# ---------- lane 2: privacy blur (teammate name, work repo/org, chat title) ----------
for it in json.load(open(f'{R}/edit/privacy.json')):
    rid = asset(it['file'], f"Privacy blur {it['seg']:03d}")[0]
    attach(it['tl'], lambda off, it=it, rid=rid: f'<asset-clip ref="{rid}" lane="2" name={qa("Privacy blur · " + it["tag"])} offset="{T(off)}" start="0s" duration="{T(it["dur"])}" videoRole="Privacy"/>')
# ---------- lane 3: data scenes ----------
hfid = asset(f'{G}/hf_scenes.mp4', 'HyperFrames data scenes')[0]; loc = 0
for a, b, k, label in HF:
    ta, tb = fr(cam2tl(a)), fr(cam2tl(b))
    attach(ta, lambda off, ta=ta, tb=tb, label=label, loc=loc: f'<asset-clip ref="{hfid}" lane="3" name={qa(label)} offset="{T(off)}" start="{T(loc)}" duration="{T(tb - ta)}" videoRole="Data"/>')
    loc += tb - ta
# ---------- lane 3: corner cam ----------
CCX = '<adjust-transform position="71.2963 -28.9352" scale="0.3472 0.3472"/>'
for i, u in enumerate(CC):
    rid = asset(u['file'], f'Corner cam {i + 1:02d}')[0]
    attach(u['tl'], lambda off, u=u, rid=rid, i=i: f'<asset-clip ref="{rid}" lane="4" name="Corner cam {i + 1:02d}" offset="{T(off)}" start="0s" duration="{T(u["dur"])}" videoRole="Corner Cam">{CCX}</asset-clip>')
# ---------- lane 4: burst ----------
bid = asset(BU['file'], 'Burst · factory workers')[0]
attach(fr(BU['tl']), lambda off: f'<asset-clip ref="{bid}" lane="5" name="Burst · AI Engineer thumbnails" offset="{T(off)}" start="0s" duration="{T(BU["frames"])}" videoRole="Burst"/>')
# ---------- lanes 5-6: names, chapters ----------
LN = {'Names': 6, 'Chapters': 7}
for o in OV:
    rid = asset(o['file'], o['name'])[0]; t = fr(o['tl'])
    attach(t, lambda off, o=o, rid=rid: f'<asset-clip ref="{rid}" lane="{LN[o["lane"]]}" name={qa(o["name"])} offset="{T(off)}" start="0s" duration="{T(fr(o["dur"]))}" videoRole={qa(o["lane"])}/>')
# ---------- audio ----------
def vol(it):
    fades = ''
    if it.get('fade_in') or it.get('fade_out'):
        fades = '<param name="amount">' + (f'<fadeIn type="easeIn" duration="{T(fr(it["fade_in"]))}"/>' if it.get('fade_in') else '') + \
                (f'<fadeOut type="easeOut" duration="{T(fr(it["fade_out"]))}"/>' if it.get('fade_out') else '') + '</param>'
    return f'<adjust-volume amount="{it["gain"]:+.1f}dB">{fades}</adjust-volume>' if fades else f'<adjust-volume amount="{it["gain"]:+.1f}dB"/>'
for it in AU['items']:
    rid = asset(it['file'], it['name'].split(' (')[0] if it['kind'] == 'sfx' else 'ES Problem Solver - Auxjack', audio_only=True)[0]
    lane, role = (-1, 'music') if it['kind'] == 'music' else (-2, 'effects')
    attach(fr(it['tl']), lambda off, it=it, rid=rid, lane=lane, role=role: f'<asset-clip ref="{rid}" lane="{lane}" name={qa(it["name"])} offset="{T(off)}" start="{T(fr(it["start"]))}" duration="{T(fr(it["dur"]))}" audioRole="{role}">{vol(it)}</asset-clip>')
# ---------- chapter markers ----------
CH = [(0, 'Intro')] + [(fr(cam2tl(c)), n) for c, n in gfx.CHAPTERS] + [(fr(cam2tl(1339.9)), 'Outro: the engineer still matters')]
for t, n in CH: attach(t, lambda off, n=n: f'<chapter-marker start="{T(off)}" duration="100/2400s" value={qa(n)} posterOffset="0s"/>')
VG = f'<adjust-volume amount="{AU["voice_gain"]:+.1f}dB"/>'
def clip_xml(p):
    kids = [x for _, x in sorted(p['kids'], key=lambda k: k[0])]
    markers = [k for k in kids if k.startswith('<chapter')]; others = [k for k in kids if not k.startswith('<chapter')]
    inner = ''.join('\n          ' + k for k in [VG] + others + markers)
    return f'        <asset-clip ref="{p["ref"]}" name="{p["name"]}" offset="{T(p["offset"])}" start="{T(p["start"])}" duration="{T(p["dur"])}" format="r1" tcFormat="NDF" audioRole="dialogue">{inner}\n        </asset-clip>'
spine_xml = '\n'.join(clip_xml(p) for p in spine)
fmts = '\n'.join(f'    <format id="{v[0]}" name="{v[1]}" frameDuration="{v[2]}" width="{k[0]}" height="{k[1]}" colorSpace="1-1-1 (Rec. 709)"/>' for k, v in formats.items())
xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.14">
  <resources>
{fmts}
{chr(10).join(assets)}
  </resources>
  <library>
    <event name="Software Factories (long form)">
      <project name="Software Factories, explained (long form v1)">
        <sequence format="r1" duration="{T(TOTAL)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k">
          <spine>
{spine_xml}
          </spine>
        </sequence>
      </project>
    </event>
  </library>
</fcpxml>
'''
open(OUT, 'w').write(xml)
print(OUT, 'duration', TOTAL / FPS, 's,', len(assets), 'assets')
