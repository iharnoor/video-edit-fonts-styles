"""High-contrast grade for IMG_0045 -> ~/Movies/FCP/img0045-rpn-graphics/img0045-rpn.cube (33^3).
Crushed blacks (toe at 0.045), a firm S-curve around 0.42, a soft shoulder above 0.80 so the skin highlights (forehead,
nose) never clip, shadows desaturated 35% (no muddy colour in the crushed areas), mids +2% saturation, a touch of
neutral-cool in the deep shadows. Punchy face, no blown skin. Usage: <venv>/python lut.py"""
import os
import numpy as np
N = 33; OUT = os.path.expanduser('~/Movies/FCP/img0045-rpn-graphics/img0045-rpn.cube')


def tone(x):
    x = np.clip((x - 0.045) / (1 - 0.045), 0, 1)                       # crush
    p = 0.42; s = np.where(x < p, p * (x / p) ** 1.45, 1 - (1 - p) * ((1 - x) / (1 - p)) ** 1.25)   # S around p
    sh = 0.80; return np.where(s > sh, sh + (1 - sh) * np.tanh((s - sh) / (1 - sh) * 1.1) / np.tanh(1.1), s)   # shoulder


g = np.linspace(0, 1, N); b, gg, r = np.meshgrid(g, g, g, indexing='ij')   # cube order: R fastest
rgb = np.stack([r, gg, b], -1).reshape(-1, 3)
Y = rgb @ np.array([0.2126, 0.7152, 0.0722]); Yt = tone(Y)
out = tone(rgb)
Yo = out @ np.array([0.2126, 0.7152, 0.0722])
sat = np.where(Yt < 0.22, 0.65 + 0.35 * Yt / 0.22, 1.02)[:, None]
out = Yo[:, None] + (out - Yo[:, None]) * sat
out += np.clip(0.18 - Yt, 0, None)[:, None] * np.array([-0.04, 0.0, 0.05])
out = np.clip(out, 0, 1)
with open(OUT, 'w') as f:
    f.write('TITLE "img0045 high contrast: crushed blacks, S-curve, skin-safe shoulder"\nLUT_3D_SIZE 33\n')
    f.writelines(f'{a:.6f} {c:.6f} {d:.6f}\n' for a, c, d in out)
print(OUT)
