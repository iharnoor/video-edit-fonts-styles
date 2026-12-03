import numpy as np, wave
def load(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
a=load('audio/cam16k.wav'); b=load('audio/scr16k.wav'); sr=16000
for t0 in [100,400,700,1000,1200]:
    seg=b[t0*sr:(t0+20)*sr]; best=None
    c0=int((t0-1.41)*sr)
    win=a[c0-800:c0+len(seg)+800]
    n=1<<int(np.ceil(np.log2(len(win)+len(seg))))
    c=np.fft.irfft(np.fft.rfft(win,n)*np.conj(np.fft.rfft(seg,n)),n)[:1601]
    k=np.argmax(c); print(t0, 'scr-cam offset s =', round(t0-(c0-800+k)/sr,4))
