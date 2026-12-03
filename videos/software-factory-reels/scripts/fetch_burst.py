"""Commons portraits for the hook burst (Silicon Valley AI leaders). Keeps PD / CC0 / CC BY only (no BY-SA). Writes SOURCES.json."""
import json, os, sys, time, urllib.request
from urllib.parse import urlencode
OUT = sys.argv[1]; UA = {'User-Agent': 'reel-burst-fetch/1.0 (video editing script)'}
PEOPLE = ['Andy Jassy']
src = {}
for p in PEOPLE:
    q = 'https://commons.wikimedia.org/w/api.php?' + urlencode(dict(action='query', generator='search', gsrsearch=f'{p} filetype:bitmap', gsrnamespace=6, gsrlimit=25,
        prop='imageinfo', iiprop='url|extmetadata|size', iiurlwidth=1280, iiextmetadatafilter='LicenseShortName|Artist', format='json'))
    d = json.load(urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=60))
    pages = sorted(d.get('query', {}).get('pages', {}).values(), key=lambda x: x.get('index', 99))
    n = 0
    for pg in pages:
        ii = pg['imageinfo'][0]; m = ii.get('extmetadata', {}); lic = m.get('LicenseShortName', {}).get('value', '')
        ok = (lic.startswith('CC BY') and 'SA' not in lic) or lic.startswith('Public domain') or lic.startswith('PD') or lic.startswith('CC0')
        if not ok or p.split()[-1].lower() not in pg['title'].lower() or ii.get('height', 0) < 500: continue
        fn = f"{p.replace(' ', '_')}_{n}.jpg"
        for k in range(3):
            try:
                open(f'{OUT}/{fn}', 'wb').write(urllib.request.urlopen(urllib.request.Request(ii['thumburl'], headers=UA), timeout=60).read()); break
            except Exception as e: time.sleep(3)
        src[fn] = dict(person=p, title=pg['title'], license=lic, artist=m.get('Artist', {}).get('value', ''), page=ii.get('descriptionurl'))
        n += 1; time.sleep(1)
        if n >= 3: break
    print(p, n)
json.dump(src, open(f'{OUT}/SOURCES.json', 'w'), indent=1)
