"""Card images + marker rects -> assets/cards/<name>.png and cards.json {name: {marks: [[[x0,y0,x1,y1], ...], ...], dark}}.
Source: apple.com homepage tribute to Warren Buffett (Dec 2, 2026), as captured in 9to5Mac's report "Apple homepage honors
key AAPL investor Warren Buffett" (Ben Lovejoy, Dec 2 2026, 1600x800 hero image, assets/dl/9to5_hero.jpg). Our own
headless capture of apple.com on Dec 3 already shows the normal homepage again, so the 9to5Mac capture is the record.
- tribute: the page area only (9to5Mac's black side bars cropped off), shown whole: name, 1930-2026, photo, the quote.
  marks: "1930-2026" (cut in), quote line 1, quote line 2 (on his words).
Usage: <venv>/python scripts/assets.py"""
import json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..'); CD = f'{R}/assets/cards'
PAD = 36


def main():
    os.makedirs(CD, exist_ok=True)
    im = Image.open(f'{R}/assets/dl/9to5_hero.jpg').convert('RGB').crop((136, 0, 1464, 800))
    bg = im.getpixel((20, 400)); out = Image.new('RGB', (im.width + 2 * PAD, im.height + 2 * PAD), bg); out.paste(im, (PAD, PAD))
    out.save(f'{CD}/tribute.png')
    o = lambda x0, y0, x1, y1: [x0 - 136 + PAD - 6, y0 + PAD - 5, x1 - 136 + PAD + 6, y1 + PAD + 6]
    meta = {'tribute': dict(marks=[[o(744, 92, 848, 105)],          # "1930-2026"
                                   [o(492, 741, 1102, 758)],        # "When you help someone in any of thousands of ways, you help the world."
                                   [o(634, 765, 959, 781)]],        # "Kindness is costless but also priceless."
                            dark=False)}
    json.dump(meta, open(f'{CD}/cards.json', 'w'), indent=1)
    for k in meta: print(k, Image.open(f'{CD}/{k}.png').size)


if __name__ == '__main__':
    main()
