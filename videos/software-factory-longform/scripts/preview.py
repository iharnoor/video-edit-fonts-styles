"""MP4 preview that mirrors the FCPXML: per segment, the base (camera full frame with the series high-contrast LUT, the screen
punched in to the same crop, or the held still) with every overlay active in that span (Data, Corner Cam, Burst, Names, Chapters)
laid on in lane order; then concat + the mix (voice +gain with a gentle leveller, bed, SFX) through a -1.5 dBTP limiter."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{R}/scripts')
from tmap import tl as cam2tl
from plan import HF
FPS = 24
D = os.path.expanduser('~/Movies/FCP/software-factory-longform'); G = f'{D}/graphics'; TMP = f'{R}/renders/chunks'; os.makedirs(TMP, exist_ok=True)
CAM = f'{R}/assets/cam.mov'; SCR = f'{R}/assets/screen.mov'; LUT = f'{G}/software-factories-high-contrast.cube'
SG = json.load(open(f'{R}/edit/segments.json')); CC = json.load(open(f'{R}/edit/cornercam.json'))
OV = json.load(open(f'{R}/edit/overlays.json')); AU = json.load(open(f'{R}/edit/audio.json')); BU = json.load(open(f'{R}/edit/burst.json'))
fr = lambda s: int(round(s * FPS))
LAYERS = []   # (tl_frame, dur_frames, file, local_start_s, x, y, order, lut)
loc = 0
for a, b, k, l in HF:
    ta, tb = fr(cam2tl(a)), fr(cam2tl(b)); LAYERS.append((ta, tb - ta, f'{G}/hf_scenes.mp4', loc / FPS, 0, 0, 2, False)); loc += tb - ta
for it in json.load(open(f'{R}/edit/privacy.json')): LAYERS.append((it['tl'], it['dur'], it['file'], 0, 0, 0, 1, False))
for u in CC: LAYERS.append((u['tl'], u['dur'], u['file'], 0, 1580, 665, 3, True))
LAYERS.append((fr(BU['tl']), BU['frames'], BU['file'], 0, 0, 0, 4, False))
for o in OV: LAYERS.append((fr(o['tl']), fr(o['dur']), o['file'], 0, 0, 0, {'Names': 5, 'Chapters': 6}[o['lane']], False))
LAYERS.sort(key=lambda l: l[6])
def job(i, s):
    a, d = s['tl'], s['dur']; out = f'{TMP}/s{i:03d}.mp4'
    if s['mode'] == 'scr':
        x, y, w = s['crop']; h = round(w * 9 / 16)
        inp = ['-ss', f'{s["scr_in_s"]:.4f}', '-t', f'{d / FPS + 0.3:.4f}', '-i', SCR]; base = f'[0:v]crop={w}:{h}:{x}:{y},scale=1920:1080:flags=lanczos,fps={FPS},setpts=PTS-STARTPTS[b0]'
    elif s['mode'] == 'still':
        inp = ['-i', s['file']]; base = f'[0:v]fps={FPS},setpts=PTS-STARTPTS[b0]'
    else:
        inp = ['-ss', f'{s["cam_in"] / FPS:.4f}', '-t', f'{d / FPS + 0.3:.4f}', '-i', CAM]; base = f'[0:v]fps={FPS},setpts=PTS-STARTPTS,lut3d={LUT}[b0]'
    fc = [base]; last = 'b0'; k = 1
    for (la, ld, f, lo, x, y, _o, lut) in LAYERS:
        s0, e0 = max(a, la), min(a + d, la + ld)
        if e0 <= s0: continue
        ss = lo + (s0 - la) / FPS; delay = (s0 - a) / FPS
        inp += ['-ss', f'{ss:.4f}', '-t', f'{(e0 - s0) / FPS:.4f}', '-i', f]
        fc.append(f'[{k}:v]fps={FPS},setpts=PTS-STARTPTS+{delay:.4f}/TB' + (f',format=rgba,lut3d={LUT}' if lut else '') + f'[l{k}]')
        fc.append(f'[{last}][l{k}]overlay={x}:{y}:eof_action=pass:format=auto[o{k}]'); last = f'o{k}'; k += 1
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-frames:v', str(d), '-r', str(FPS),
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-an', out], capture_output=True, text=True)
    if r.returncode: print(i, r.stderr[-600:])
    return out
MAKEUP = 5.6   # the 2:1 leveller drops the voice ~5.6 LU; brings the preview back to -14 LUFS
if '--audio-only' not in sys.argv:
    todo = list(enumerate(SG))
    if '--only' in sys.argv:   # re-render only the chunks under the given layer orders (e.g. --only 1,2)
        want = {int(v) for v in sys.argv[sys.argv.index('--only') + 1].split(',')}
        hfr = [(l[0], l[0] + l[1]) for l in LAYERS if l[6] in want]
        todo = [(i, s) for i, s in todo if any(s['tl'] < b and a < s['tl'] + s['dur'] for a, b in hfr) or str(i) in sys.argv[sys.argv.index('--only') + 2:]]
    with ThreadPoolExecutor(6) as ex: list(ex.map(lambda a: job(*a), todo))
    outs = [f'{TMP}/s{i:03d}.mp4' for i in range(len(SG))]
    open(f'{TMP}/list.txt', 'w').write(''.join(f"file '{o}'\n" for o in outs))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-c', 'copy', f'{TMP}/video.mp4'], check=True)
inp = ['-i', f'{R}/audio/voice_raw.wav']; fc = [f'[0:a]volume={AU["voice_gain"]}dB,acompressor=threshold=-20dB:ratio=2:attack=15:release=250:makeup=1,volume={MAKEUP}dB[v]']; mix = ['[v]']
for j, it in enumerate(AU['items'], 1):
    inp += ['-ss', f'{it["start"]:.4f}', '-t', f'{it["dur"]:.4f}', '-i', it['file']]
    f = f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={it["gain"]}dB'
    if it.get('fade_in'): f += f',afade=t=in:d={it["fade_in"]}'
    if it.get('fade_out'): f += f',afade=t=out:st={it["dur"] - it["fade_out"]:.3f}:d={it["fade_out"]}'
    f += f',adelay={int(it["tl"] * 1000)}|{int(it["tl"] * 1000)}[x{j}]'; fc.append(f); mix.append(f'[x{j}]')
fc.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.84:level=false[m]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fc), '-map', '[m]', '-ar', '48000', f'{R}/audio/mix.wav'], check=True)
OUT = f'{D}/software_factory_longform_preview.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/video.mp4', '-i', f'{R}/audio/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], check=True)
print(OUT)
