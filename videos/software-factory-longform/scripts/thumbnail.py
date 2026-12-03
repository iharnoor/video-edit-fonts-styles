"""YouTube thumbnail: "11,000 PRs" reaction. Left: a tilted wall of the 7 AI Engineer software-factory talk thumbnails (cut from
his Excalidraw slide) + the REA page he added in FCP. Right: Harnoor's surprised-"O" still (IMG_0059 457.67 s), cut out with Apple
Vision person segmentation, violet rim. Series look: #050505 floor, violet glow, pixel grid, Pixelify Bold caps, ultraviolet #9B4DFF.
Writes 1920x1080 PNG master + 1280x720 JPG (<2 MB) to ~/Movies/FCP/software-factory-longform/thumbnail/."""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.expanduser('~/Movies/FCP/software-factory-longform/thumbnail'); os.makedirs(OUT, exist_ok=True)
PX = f'{R}/../../fonts/pixelifysans/PixelifySans[wght].ttf'
W, H = 1920, 1080; ACC = (155, 77, 255); INK = (255, 255, 255)
ME = sys.argv[1] if len(sys.argv) > 1 else 'me_2'
NOTEXT = '--no-text' in sys.argv
HYPE = '--overhyped' in sys.argv
PRS = '--prs-mono' in sys.argv
def arg(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
HEAD = arg('--head')   # headline in Poppins Black (the 'Overhyped' style); --hl = the word set in ultraviolet; --slug = file tag
HL = arg('--hl', ''); SLUG = arg('--slug', 'head'); HSIZE = int(arg('--size', '150'))   # "11,000 PRs" in SF Mono Heavy, plain white (Harnoor: simple, coder-friendly)
SUBTLE = '--subtle-glow' in sys.argv   # Harnoor: keep a subtle purple gradient behind, no rim
PLAIN = '--no-rim' in sys.argv   # Harnoor: no purple rim on him and no purple glow behind him   # "Overhyped..?" headline in Poppins Black (he didn't like the pixel 11,000)   # clean version: the card wall fills the left, no type
REA = f'{R}/assets/thumbs/rea.png'   # REA page Harnoor added in FCP (Screenshot 2026-11-30 at 9.51.01 AM)
VT = f'{R}/../../fonts/vt323/VT323-Regular.ttf'
def font(sz, vt=False):
    if vt: return ImageFont.truetype(VT, sz)
    f = ImageFont.truetype(PX, sz); f.set_variation_by_name('Bold'); return f
# floor
bg = Image.new('RGBA', (W, H), (5, 5, 5, 255)); d = ImageDraw.Draw(bg)
for x in range(0, W, 48): d.line([(x, 0), (x, H)], fill=(22, 22, 22, 255), width=2)
for y in range(0, H, 48): d.line([(0, y), (W, y)], fill=(22, 22, 22, 255), width=2)
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([1150, 120, 2000, 1150], fill=(155, 77, 255, 150))
if SUBTLE:
    g2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g2).ellipse([1050, 60, 2050, 1200], fill=(155, 77, 255, 62))
    bg.alpha_composite(g2.filter(ImageFilter.GaussianBlur(200)))
elif not PLAIN: bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(160)))
# card wall
cards = [Image.open(f'{R}/assets/thumbs/t{k}.png').convert('RGB') for k in range(7)]
rea = Image.open(REA).convert('RGB').crop((76, 0, 1520, 812))   # title, logo, tagline, badges
cards = cards[:3] + [cards[6]] + cards[3:6] + [rea]   # Harnoor: Rethinking Claude Code in the REA slot
wall = Image.new('RGBA', (1500, 1250), (0, 0, 0, 0))
cw = 440
pos = [(0, 0), (470, 0), (940, 0), (235, 270), (705, 270), (0, 540), (470, 540), (940, 540)]
for k, (c, (x, y)) in enumerate(zip(cards, pos)):
    ch = round(cw * 212 / 381)
    im = ImageOps.fit(c, (cw, ch), Image.LANCZOS, centering=(0.5, 0.35))
    im = ImageEnhance.Brightness(im).enhance(0.82)
    fr = Image.new('RGBA', (cw + 12, ch + 12), (255, 255, 255, 255)); fr.paste(im, (6, 6))
    sh = Image.new('RGBA', fr.size, (0, 0, 0, 200))
    wall.alpha_composite(sh, (x + 60 + 12, y + 120 + 12)); wall.alpha_composite(fr, (x + 60, y + 120))
wall = wall.rotate(7, resample=Image.BICUBIC, expand=False)
bg.alpha_composite(wall, (-170, 60) if NOTEXT else ((-170, 150) if (HYPE or PRS or HEAD) else (-170, 210)))
# darken the left for the type
grad = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(grad)
for y in range(H): gd.line([(0, y), (W, y)], fill=int(170 * max(0, 1 - y / 560)))
shade = Image.new('RGBA', (W, H), (5, 5, 5, 255)); shade.putalpha(grad)
if not NOTEXT and not HYPE and not PRS and not HEAD: bg.alpha_composite(shade)
# me
me = Image.open(f'{R}/edit/thumbnail/{ME}.png').convert('RGBA')
bb = me.getbbox(); me = me.crop(bb)
s = 1000 / me.height; me = me.resize((round(me.width * s), round(me.height * s)), Image.LANCZOS)
me = ImageEnhance.Contrast(me).enhance(1.12); me = ImageEnhance.Brightness(me).enhance(1.12)
a = me.getchannel('A'); rim = Image.new('RGBA', me.size, ACC + (255,)); rim.putalpha(a.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(6)))
mx = W - me.width + 300; my = H - me.height + 40
if ME == 'me_ref':   # Harnoor's own thumbnail photo (blazer): already cropped at its right/bottom edges, so flush to the corner
    s2 = 1080 / me.height
    if abs(s2 - 1) > 1e-3:
        me = Image.open(f'{R}/edit/thumbnail/{ME}.png').convert('RGBA'); me = me.crop(me.getbbox()); me = me.resize((round(me.width * 1080 / me.height), 1080), Image.LANCZOS)
        a = me.getchannel('A'); rim = Image.new('RGBA', me.size, ACC + (255,)); rim.putalpha(a.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(6)))
    mx = W - me.width; my = H - me.height
if ME == 'me_jacket':   # jacket photo, pre-cropped and pre-scaled (raised elbow runs off the right edge)
    me = Image.open(f'{R}/edit/thumbnail/{ME}.png').convert('RGBA')
    me = ImageEnhance.Contrast(me).enhance(1.08); me = ImageEnhance.Brightness(me).enhance(1.06)
    mx = W - me.width + 120; my = H - me.height
if PLAIN:   # no rim: choke the matte so the old backdrop's light fringe on hair/ears goes away
    me.putalpha(me.getchannel('A').filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2)))
(None if PLAIN else bg.alpha_composite(rim, (mx, my))); bg.alpha_composite(me, (mx, my))
# type
def stroked(text, sz, fill, stroke=14, scol=(0, 0, 0), vt=False):
    f = font(sz, vt); d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    l, t, r, b = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
    im = Image.new('RGBA', (r - l + 20, b - t + 20), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); dd.fontmode = '1'
    dd.text((10 - l, 10 - t), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=scol); return im
TAG = '_no_text' if NOTEXT else ('_overhyped' if HYPE else ('_mono' if PRS else (f'_{SLUG}' if HEAD else '')))
if HEAD:
  f = ImageFont.truetype(f'{R}/../../fonts/poppins/Poppins-Black.ttf', HSIZE)
  x = 60; y = 30; dd = ImageDraw.Draw(bg); words = HEAD.split(' '); sp = dd.textlength(' ', font=f)
  sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); cx = x
  for w_ in words: sd.text((cx + 8, y + 10), w_, font=f, fill=(0, 0, 0, 235)); cx += dd.textlength(w_, font=f) + sp
  bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); bg.alpha_composite(sh)
  cx = x
  for w_ in words:
      dd.text((cx, y), w_, font=f, fill=(ACC if w_ == HL else INK), stroke_width=(4 if w_ == HL else 0), stroke_fill=(255, 255, 255)); cx += dd.textlength(w_, font=f) + sp
elif PRS:
  f = ImageFont.truetype('/System/Library/Fonts/SFNSMono.ttf', 168); f.set_variation_by_name('Heavy'); txt = '11,000 PRs'
  x = 60; y = 34
  sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0, 230))
  bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); bg.alpha_composite(sh)
  ImageDraw.Draw(bg).text((x, y), txt, font=f, fill=INK)
elif HYPE:
  POP = f'{R}/../../fonts/poppins/Poppins-Black.ttf' if os.path.exists(f'{R}/../../fonts/poppins/Poppins-Black.ttf') else f'{R}/../../fonts/poppins/Poppins-ExtraBold.ttf'
  f = ImageFont.truetype(POP, 150); txt = 'Overhyped..?'
  d0 = ImageDraw.Draw(bg); l, t, r, b = d0.textbbox((0, 0), txt, font=f)
  x = 60; y = 30
  sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0, 230))
  bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); bg.alpha_composite(sh)
  ImageDraw.Draw(bg).text((x, y), txt, font=f, fill=INK)
elif not NOTEXT:
  n = stroked('11,000', 330, ACC, 12, (255, 255, 255), vt=True)   # VT323 for numbers (Pixelify's 1 reads as 7)
  n_sh = Image.new('RGBA', n.size, (0, 0, 0, 255)); n_sh.putalpha(n.getchannel('A'))
  bg.alpha_composite(n_sh, (50 + 12, 20 + 12)); bg.alpha_composite(n, (50, 20))
  p = stroked('PRs?!', 190, INK, 12)
  p_sh = Image.new('RGBA', p.size, (0, 0, 0, 255)); p_sh.putalpha(p.getchannel('A')); bg.alpha_composite(p_sh, (72 + 12, n.height + 12)); bg.alpha_composite(p, (72, n.height))
bg.convert('RGB').save(f'{OUT}/thumbnail_11000_PRs_{ME}{TAG}.png')
bg.convert('RGB').resize((1280, 720), Image.LANCZOS).save(f'{OUT}/thumbnail_11000_PRs_{ME}{TAG}_1280.jpg', quality=92)
print(f'{OUT}/thumbnail_11000_PRs_{ME}{TAG}_1280.jpg')
