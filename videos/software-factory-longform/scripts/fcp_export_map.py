"""Read Harnoor's FCP export: spine clips (with nested/connected clips resolved to absolute timeline seconds), and map camera times
(IMG_0059 source seconds) to his timeline. Used to place new overlays on his project without touching his spine."""
import sys, re, xml.etree.ElementTree as ET
from fractions import Fraction
EXP = '/Users/harnoor/Movies/FCP Exported/Software Factories, explained (long form v1).fcpxmld/Info.fcpxml'
def t(v):
    if not v: return Fraction(0)
    v = v.rstrip('s'); return Fraction(v) if '/' not in v else Fraction(int(v.split('/')[0]), int(v.split('/')[1]))
root = ET.parse(EXP).getroot()
assets = {a.get('id'): a for a in root.iter('asset')}
seq = root.find('.//sequence'); spine = seq.find('spine')
SP = []   # (tl0, start, dur, ref, name, el)
for el in spine:
    SP.append(dict(tl=t(el.get('offset')), start=t(el.get('start')), dur=t(el.get('duration')), ref=el.get('ref'), name=el.get('name'), tag=el.tag, el=el))
def conn(parent):
    """connected clips of a spine item, absolute times"""
    out = []
    for c in parent:
        if c.get('lane') is None or c.get('offset') is None: continue
        a = parent_tl = None
        out.append(dict(lane=int(c.get('lane')), tl=SP_ITEM['tl'] + t(c.get('offset')) - SP_ITEM['start'], dur=t(c.get('duration')), name=c.get('name'), ref=c.get('ref'), enabled=c.get('enabled', '1')))
    return out
ALL = []
for SP_ITEM in SP:
    ALL += conn(SP_ITEM['el'])
CAM = [k for k, a in assets.items() if a.get('name') == 'IMG_0059']
def cam2tl(cam):
    best = None
    for s in SP:
        if s['ref'] in CAM and s['start'] <= Fraction(cam).limit_denominator(2400) <= s['start'] + s['dur']:
            return float(s['tl'] + Fraction(cam).limit_denominator(2400) - s['start'])
        if s['ref'] in CAM and s['start'] > cam and (best is None or s['start'] < best['start']): best = s
    return float(best['tl']) if best else None
if __name__ == '__main__':
    print('sequence', float(t(seq.get('duration'))), 's; spine items', len(SP), {x['tag'] for x in SP}, 'refs', {x['ref'] for x in SP})
    lanes = {}
    for c in ALL: lanes.setdefault(c['lane'], []).append(c)
    for l in sorted(lanes): print('lane', l, len(lanes[l]), sorted({re.sub(r'\d+', '#', c['name'] or '') for c in lanes[l]})[:6])
    for c in sorted([c for c in ALL if 'Chapter' in (c['name'] or '') or 'Burst' in (c['name'] or '')], key=lambda c: c['tl']):
        print(f"{float(c['tl']):8.2f} lane {c['lane']} {c['name']} enabled={c['enabled']}")
