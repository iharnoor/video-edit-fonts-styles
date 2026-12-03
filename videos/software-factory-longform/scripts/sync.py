import numpy as np, wave, sys
def env(p, hop=160):
    w=wave.open(p); n=w.getnframes(); x=np.frombuffer(w.readframes(n),np.int16).astype(np.float32)/32768
    m=len(x)//hop; x=x[:m*hop].reshape(m,hop); return np.sqrt((x**2).mean(1))
a=env('audio/cam16k.wav'); b=env('audio/scr16k.wav')  # 10ms
def norm(v): v=np.log(v+1e-4); return (v-v.mean())/v.std()
A=norm(a); B=norm(b)
n=1<<int(np.ceil(np.log2(len(A)+len(B))))
c=np.fft.irfft(np.fft.rfft(A,n)*np.conj(np.fft.rfft(B,n)),n)
lag=np.argmax(c); 
if lag>n//2: lag-=n
print('global lag (cam - scr) s:',lag/100, 'peak',c.max()/len(B))
# local checks: chunks of scr 60s, search around
for t0 in range(60,1200,120):
    seg=B[t0*100:(t0+60)*100]
    best=None
    for L in range(lag-300,lag+301):
        s=t0*100+L
        if s<0 or s+len(seg)>len(A): continue
        r=np.dot(A[s:s+len(seg)],seg)/len(seg)
        if best is None or r>best[1]: best=(L,r)
    print(t0, best[0]/100 if best else None, round(best[1],3) if best else None)
