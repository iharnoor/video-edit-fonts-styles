"""Camera framing for the Software Factories reels. IMG_0059 is a LANDSCAPE 1920x1080 24p camera (-180 rotation tag; ffmpeg and FCP
show it upright); the reel is 1080x1920. One static transform per piece from an Apple Vision box, uniform scale, never mirrored:
  split : near 1:1 (s = 1.0, Harnoor's IMG_0045 pass: scale ~1, one shared transform for all split clips of a reel, faces.py gives
          them one median box). Face centred left-right; the source top sits 20 px behind the seam (his hair tucked under it).
  face  : 1.25x, footage centred vertically (y 285-1635) on BLACK (no blurred backdrop); the band above holds the opening title,
          the band below the captions. Never the 1.78x cover zoom (too tight on his face).
  full  : camera hidden (full-screen burst)
Display px = s * source px; ox, oy = where the source's top-left lands. FCP: a 1920x1080 asset is conformed 'fit' into 1080x1920
(scale 0.5625 = 1 FCP unit), so FCP scale = s / 0.5625; position units are 1/100 of the frame height (19.2 px)."""
W, H, SEAM = 1080, 1920, 960
SW, SH = 1920, 1080
HAIR, CHIN = 0.62, 1.03
FIT = 1080 / 1920
S_FACE, S_SPLIT, TUCK = 1.25, 1.0, 20


def xform(mode, f, src='cam'):
    if mode == 'full':
        return dict(mode='full', s=1.0, ox=0.0, oy=0.0, fcp_scale=1.0, fcp_pos=[0.0, 0.0], fill=0)
    fx = f['x'] + f['w'] / 2; top, chin = f['y'] - HAIR * f['h'], f['y'] + CHIN * f['h']
    if mode == 'face':
        s = S_FACE; oy = round((H - SH * s) / 2)
    else:
        s = S_SPLIT; oy = SEAM - TUCK
    ox = min(0.0, max(W - SW * s, 540 - s * fx))
    lo_y = SEAM if mode == 'split' else 0
    uncovered = max(0, ox) + max(0, W - (ox + SW * s)) + max(0, oy - lo_y) + max(0, H - (oy + SH * s))
    xc, yc = ox + SW / 2 * s, oy + SH / 2 * s
    return dict(mode=mode, s=round(s, 4), ox=round(ox, 2), oy=round(oy, 2), face_x=round(ox + s * fx, 1), head_y=round(oy + s * top),
                chin_y=round(oy + s * chin), face_c=[round(ox + s * fx, 1), round(oy + s * (f['y'] + f['h'] / 2), 1)], face_w=round(s * f['w'], 1),
                fill=round(uncovered), fcp_scale=round(s / FIT, 4), fcp_pos=[round((xc - 540) / 19.2, 4), round((960 - yc) / 19.2, 4)])
