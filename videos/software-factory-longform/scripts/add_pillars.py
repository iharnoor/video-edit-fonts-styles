"""Adds the 4-pillar MP4s to Harnoor's own FCP export (the source of truth) without touching his spine.
- reads  ~/Movies/FCP Exported/Software Factories, explained (long form v1).fcpxmld/Info.fcpxml
- writes ~/Movies/FCP/software-factory-longform/Software Factories, explained (long form v1) - updated.fcpxml
Pillars go on lane 9 ("Pillars", above every other lane) as connected clips with their own reveal SFX (audioRole effects):
00 all blurred at 0:10.5 (over "Let's talk about all of that in depth"), 01-04 on the chapter cards they replace (What it is,
Hype vs reality, Inside a factory, Build yours). Those 4 chapter cards and their gear ticks are disabled (enabled="0"), not deleted.
The project is renamed "... - pillars" and its uid dropped, so importing adds a new project next to his."""
import os, re, urllib.parse, xml.etree.ElementTree as ET
from fractions import Fraction
EXP = '/Users/harnoor/Movies/FCP Exported/Software Factories, explained (long form v1).fcpxmld/Info.fcpxml'
OUT = os.path.expanduser('~/Movies/FCP/software-factory-longform/Software Factories, explained (long form v1) - updated.fcpxml')
PD = os.path.expanduser('~/Movies/FCP/software-factory-longform/pillars')
def t(v):
    v = (v or '0s').rstrip('s'); return Fraction(int(v.split('/')[0]), int(v.split('/')[1])) if '/' in v else Fraction(v)
def T(fr): fr = Fraction(fr).limit_denominator(2400); return f'{fr.numerator * (2400 // fr.denominator)}/2400s' if 2400 % fr.denominator == 0 else f'{fr.numerator}/{fr.denominator}s'
src = open(EXP, encoding='utf-8').read()
root = ET.fromstring(src.split('<!DOCTYPE fcpxml>', 1)[1])
res = root.find('resources'); seq = root.find('.//sequence'); spine = seq.find('spine')
proj = root.find('.//project'); proj.set('name', proj.get('name') + ' - pillars'); proj.attrib.pop('uid', None)
# chapter cards in his timeline (absolute seconds)
SP = [dict(tl=t(c.get('offset')), start=t(c.get('start')), dur=t(c.get('duration')), el=c) for c in spine]
def find(name):
    for s in SP:
        for c in s['el']:
            if c.get('name') == name: return s['tl'] + t(c.get('offset')) - s['start'], c
    raise KeyError(name)
PILLARS = [('pillar_00_all_blurred_hook.mp4', 'Pillars 00 · all blurred (hook)', Fraction(252, 24), None),
           ('pillar_01_what_it_is.mp4', 'Pillar 01 · What it is', None, 'Chapter 01 What it is'),
           ('pillar_02_hype_vs_reality.mp4', 'Pillar 02 · Hype vs reality', None, 'Chapter 04 Hype vs reality'),
           ('pillar_03_how_it_runs.mp4', 'Pillar 03 · How it runs', None, 'Chapter 05 Inside a factory'),
           ('pillar_04_build_yours.mp4', 'Pillar 04 · Build yours', None, 'Chapter 08 Build yours')]
fmt1080 = next(f.get('id') for f in res.findall('format') if f.get('name') == 'FFVideoFormat1080p24')
done = []
for k, (fn, name, at, chap) in enumerate(PILLARS):
    if chap:
        at, card = find(chap); card.set('enabled', '0')
        _, tick = find(f'sfx tick ({chap})'); tick.set('enabled', '0')
    rid = f'rP{k}'
    a = ET.SubElement(res, 'asset', {'id': rid, 'name': fn[:-4], 'start': '0s', 'duration': '9600/2400s', 'hasVideo': '1', 'format': fmt1080,
                                      'hasAudio': '1', 'audioSources': '1', 'audioChannels': '2', 'audioRate': '48000'})
    ET.SubElement(a, 'media-rep', {'kind': 'original-media', 'src': 'file://' + urllib.parse.quote(f'{PD}/{fn}')})
    s = next(s for s in SP if s['tl'] <= at < s['tl'] + s['dur'])
    clip = ET.Element('asset-clip', {'ref': rid, 'lane': '9', 'offset': T(s['start'] + at - s['tl']), 'name': name, 'start': '0s',
                                     'duration': '96/24s'.replace('96/24s', '9600/2400s'), 'tcFormat': 'NDF', 'videoRole': 'Pillars', 'audioRole': 'effects'})
    kids = list(s['el']); pos = next((i for i, c in enumerate(kids) if c.tag in ('marker', 'chapter-marker', 'rating', 'keyword', 'analysis-marker')), len(kids))
    s['el'].insert(pos, clip); done.append((float(at), name, s['el'].get('name')))
xml = '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n\n' + ET.tostring(root, encoding='unicode') + '\n'
open(OUT, 'w', encoding='utf-8').write(xml)
for d in done: print(f'{d[0]:8.2f}s  {d[1]}  (in {d[2]})')
print(OUT)
