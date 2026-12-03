"""Full-frame match-cut burst on "software factories" (long form: no split open, the burst plays full frame over the opening line).
Harnoor (Nov 30): the burst is the AI Engineer software-factory talk thumbnails from his Excalidraw slide, 4 frames each at 24 fps, each face pinned to Harnoor's Apple Vision face box on the landing frame
(1920 px: x 707, y 164, 450x450). Open areas stay black. Writes graphics/burst.mov (ProRes 422 HQ) + edit/burst.json."""
import json, os, subprocess, sys, importlib.util
from PIL import Image, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{R}/scripts')
from tmap import tl
spec = importlib.util.spec_from_file_location('kit', f'{R}/../img0047-rpn/scripts/kit.py'); kit = importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
FPS, FPI = 24, 4
G = os.path.expanduser('~/Movies/FCP/software-factory-longform/graphics'); B = f'{R}/../img0046-rpn/assets/burst'
# The seven AI Engineer software-factory talk thumbnails from Harnoor's own Excalidraw slide ("WTF is Software Factory?"),
# cut from the screen recording (camera 40 s; assets/thumbs/tN.png, 381x212). Boxes = Apple Vision face boxes on 4x upscales, /4.
THUMBS = f'{R}/assets/thumbs'
PORTRAITS = [('t0.png', (253, 39, 58, 58)),    # Cooke - You're doing it wrong
             ('t1.png', (152, 26, 58, 58)),    # Tizkova - Agents aren't enough
             ('t2.png', (265, 32, 70, 70)),    # Lloyd - Build the factory
             ('t3.png', (180, 34, 60, 60)),    # Reyes - Ship production software in minutes
             ('t4.png', (159, 35, 66, 66)),    # Zakariasson - Build your own software factory
             ('t5.png', (259, 44, 82, 82)),    # Palmie - Engineers become managers
             ('t6.png', (160, 46, 71, 71))]    # Hallie - Rethinking Claude Code
TARGET, SIZE = (707 + 225, 164 + 225), 450
CREDIT = 'THUMBNAILS: AI ENGINEER ON YOUTUBE'
os.makedirs(f'{G}/burst_png', exist_ok=True)
cr = kit.text_im(CREDIT, 26, kit.INK, vt=True, track=1)
for k, (fn, (x, y, w, h)) in enumerate(PORTRAITS):
    im = Image.open(f'{THUMBS}/{fn}').convert('RGBA'); s = max(1920 / im.width, 0.8 * SIZE / w)   # fill the width, face close to his size
    big = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 60, 2))
    fr = Image.new('RGBA', (1920, 1080), (0, 0, 0, 255)); fr.alpha_composite(big, (round(TARGET[0] - (x + w / 2) * s), round(TARGET[1] - (y + h / 2) * s)))
    ImageDraw.Draw(fr).rectangle([40, 1010, 40 + cr.width + 28, 1050], fill=(0, 0, 0, 200)); fr.alpha_composite(cr, (54, 1030 - cr.height // 2))
    fr.convert('RGB').save(f'{G}/burst_png/b{k}.png')
lst = f'{G}/burst_png/list.txt'
open(lst, 'w').write(''.join(f"file 'b{k}.png'\nduration {FPI/FPS}\n" for k in range(len(PORTRAITS))) + f"file 'b{len(PORTRAITS)-1}.png'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', lst, '-r', str(FPS), '-frames:v', str(FPI * len(PORTRAITS)), '-pix_fmt', 'yuv422p10le',
                '-c:v', 'prores_ks', '-profile:v', '3', f'{G}/burst.mov'], check=True)
t0 = round(tl(6.385) * FPS) / FPS
json.dump(dict(file=f'{G}/burst.mov', tl=t0, frames=FPI * len(PORTRAITS), credit=CREDIT, items=[p for p, _ in PORTRAITS]), open(f'{R}/edit/burst.json', 'w'), indent=1)
print('burst at', t0, 's,', FPI * len(PORTRAITS), 'frames')
