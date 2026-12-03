import json,sys
t=json.load(open(sys.argv[1]));W=t['words']
line=[];out=open(sys.argv[2],'w')
for i,w in enumerate(W):
    if not line: st=w['start'];i0=i
    line.append(w['text'])
    gap=(W[i+1]['start']-w['end'])/1000 if i+1<len(W) else 9
    if w['text'][-1:] in '.?!' or gap>0.9 or len(line)>30:
        out.write(f"[{i0}-{i}] {st/1000:.2f}-{w['end']/1000:.2f} {' '.join(line)}{'  ||gap %.1f'%gap if gap>0.9 else ''}\n"); line=[]
