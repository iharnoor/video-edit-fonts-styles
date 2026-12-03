"""Cold open for IMG_0064 (Harnoor, Nov 30: "5 second hook 32:44 use from above"): Nikhil Kamath, "Who's Paying for the AI
Boom—and Can It Last? | WTF is AI?" (YouTube YU-RrDdyx34). Line: "The inference guys are just repackaging compute, open source
models, and selling it, right?"  Video time 32:44.10 -> 32:50.43 (190 frames at 30 fps; his close-up ends at 32:50.40, the
last frame holds over the wide shot so "right?" finishes). The section file (yt-dlp --download-sections "*32:38-32:56") is
~/Movies/FCP/img0064-rpn-graphics/yt_dl_untrusted/hook_raw.mp4 (1920x1080 25p); its t=0 is 32:38.00.

Writes renders/<reel>/ (a and b share it):
  opener.mov   ProRes 422 HQ + his audio (levelled to -14 LUFS, limited at -1.5 dBTP): the series floor, his close-up as a
               framed square card (coral rim, slow push), the title band above it stays clear for title.mov
  credit.mov   ProRes 4444 alpha, own lane: the "NIKHIL KAMATH · WTF IS AI?" tag + his line as captions
  opener.json  frames, source in/out, audio gain
Usage: <venv>/python opener.py"""
import json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *

SRCV = os.path.expanduser('~/Movies/FCP/img0064-rpn-graphics/yt_dl_untrusted/hook_raw.mp4'); OFF = 32 * 60 + 38.0
T_IN, N, LAST_CU = 6.10, 190, 12.40        # section-file seconds; LAST_CU = his close-up ends (scdet 12.40)
CROP = (660, 0, 1740, 1080)                # square around his head in the close-up
CARD_CY, CARD = 1010, 940
CREDIT = 'NIKHIL KAMATH · WTF IS AI?'
LINE = [('THE INFERENCE GUYS', 6.16), ('ARE JUST', 7.33), ('REPACKAGING', 7.67), ('COMPUTE,', 9.46), ('OPEN SOURCE', 10.28),
        ('MODELS,', 11.15), ('AND SELLING IT,', 11.56), ('RIGHT?', 12.14)]
OUTS = [f'{R}/renders/a', f'{R}/renders/b']


def frames():
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{T_IN:.4f}', '-i', SRCV, '-vf', 'fps=30', '-frames:v', str(N),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for f in range(N):
        b = p.stdout.read(1920 * 1080 * 3)
        if len(b) == 1920 * 1080 * 3 and T_IN + f / FPS < LAST_CU - 1e-3: last = Image.frombytes('RGB', (1920, 1080), b)
        yield last
    p.wait()


def compose(src, f):
    t = f / FPS; fr = base(H)
    c = src.crop(CROP).convert('RGBA'); z = CARD * (1 + 0.03 * ease(t / 6.0)); c = c.resize((round(z), round(z)), Image.LANCZOS)
    rim = Image.new('RGBA', (c.width + 12, c.height + 12), ACC + (255,)); rim.alpha_composite(c, (6, 6))
    paste_c(fr, shadow(rim), 540, CARD_CY)
    return fr


def credit_frame(f):
    t = T_IN + f / FPS; fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if f >= 6:
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); tag(layer, CREDIT, cx=540, y=CARD_CY + CARD / 2 + 26, size=32)
        fr = fade(layer, ease((f - 6) / 6))
    k = max([i for i, (_, s) in enumerate(LINE) if t >= s - 0.02] or [-1])
    if k >= 0:
        ims = [text_im(p, 60, ACC, vt=True, track=1) if p == 'REPACKAGING' else text_im(p, 48, INK, track=2) for p in LINE[k][0].split(' ')]
        box_caption(ims, 1700, fr)
    return fr


def main():
    out = OUTS[0]; os.makedirs(out, exist_ok=True)
    vid = f'{out}/opener_v.mov'
    pr = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                           '-c:v', 'prores_ks', '-profile:v', '3', '-pix_fmt', 'yuv422p10le', '-vendor', 'apl0', vid], stdin=subprocess.PIPE)
    for f, im in enumerate(frames()):
        fr = compose(im, f); pr.stdin.write(fr.convert('RGB').tobytes())
        if f in (0, 95, N - 1):
            st = fr.copy(); st.alpha_composite(credit_frame(f)); st.convert('RGB').resize((540, 960)).save(f'{out}/opener_{f:03d}.png')
    pr.stdin.close(); pr.wait()
    d = N / FPS
    m = subprocess.run(['ffmpeg', '-nostdin', '-v', 'info', '-ss', f'{T_IN:.4f}', '-t', f'{d:.4f}', '-i', SRCV, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    I = float(m.rsplit('I:', 1)[1].split('LUFS')[0]); TP = float(m.rsplit('Peak:', 1)[1].split('dBFS')[0]); g = round(-14 - I, 1)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{T_IN:.4f}', '-t', f'{d:.4f}', '-i', SRCV, '-vn', '-ac', '2', '-ar', '48000',
                    '-af', f'afade=t=in:d=0.04,afade=t=out:st={d - 0.06:.3f}:d=0.06', '-c:a', 'pcm_s24le', f'{out}/opener_raw.wav'], check=True)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{out}/opener_raw.wav', '-af', f'volume={g}dB,alimiter=limit=0.82:attack=2:release=40:level=false',
                    '-ar', '48000', '-c:a', 'pcm_s24le', f'{out}/opener_lev.wav'], check=True)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', vid, '-i', f'{out}/opener_lev.wav', '-map', '0:v', '-map', '1:a', '-c', 'copy', f'{out}/opener.mov'], check=True)
    os.remove(vid)
    cr = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                           '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', f'{out}/credit.mov'], stdin=subprocess.PIPE)
    for f in range(N): cr.stdin.write(credit_frame(f).tobytes())
    cr.stdin.close(); cr.wait()
    ts = lambda s: f'{int(s // 60)}:{s % 60:05.2f}'
    json.dump(dict(frames=N, video_in=ts(OFF + T_IN), video_out=ts(OFF + T_IN + N / FPS), src='https://www.youtube.com/watch?v=YU-RrDdyx34', gain_db=g, I=I, TP=TP,
                   credit=CREDIT, text='The inference guys are just repackaging compute, open source models, and selling it, right?'),
              open(f'{out}/opener.json', 'w'), indent=1)
    for o in OUTS[1:]:
        os.makedirs(o, exist_ok=True)
        for fn in ('opener.mov', 'credit.mov', 'opener.json', 'opener_lev.wav'): shutil.copy2(f'{out}/{fn}', f'{o}/{fn}')
    print('opener', N, 'frames', round(N / FPS, 3), 's;', ts(OFF + T_IN), '->', ts(OFF + T_IN + N / FPS), '; audio', I, 'LUFS', TP, 'dBTP -> gain', g)


if __name__ == '__main__':
    main()
