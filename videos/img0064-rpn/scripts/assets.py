"""Card images + marker rects -> assets/cards/<name>.png and cards.json {name: {marks: [[[x0,y0,x1,y1], ...], ...], dark}}.
Source: vLLM blog, "vLLM: Easy, Fast, and Cheap LLM Serving with PagedAttention" (Kwon, Li et al., June 20 2023,
blog.vllm.ai/2023/06/20/vllm.html), headless Chrome capture at 2x, Nov 30 2026, in
~/Movies/FCP/img0064-rpn-graphics/pages_dl_untrusted/vllm_raw.png.
- kv: "The Secret Sauce: PagedAttention" paragraph and both KV-cache bullets, whole (every sentence complete). Marks:
  0 "Its size depends on the sequence length,"  1 "waste 60% – 80% of memory"  2 "efficiently managing the KV cache presents a significant challenge."
Usage: <venv>/python scripts/assets.py"""
import json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{HERE}/..'); CD = f'{R}/assets/cards'
SRC = os.path.expanduser('~/Movies/FCP/img0064-rpn-graphics/pages_dl_untrusted')
PAD = 36


def main():
    os.makedirs(CD, exist_ok=True)
    im = Image.open(f'{SRC}/vllm_raw.png').convert('RGB'); c = im.crop((30, 3470, 1600, 4030)); bg = c.getpixel((1560, 300))
    out = Image.new('RGB', (c.width + 2 * PAD, c.height + 2 * PAD), bg); out.paste(c, (PAD, PAD)); out.save(f'{CD}/kv.png')
    o = lambda r: [r[0] + PAD, r[1] + PAD, r[2] + PAD, r[3] + PAD]
    meta = {'kv': dict(marks=[[o([212, 395, 842, 437])], [o([198, 497, 690, 541])], [o([194, 446, 1032, 489])]], dark=True)}
    json.dump(meta, open(f'{CD}/cards.json', 'w'), indent=1)
    print('kv', out.size, bg)


if __name__ == '__main__':
    main()
