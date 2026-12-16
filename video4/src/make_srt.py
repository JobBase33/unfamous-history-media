import json, math, re, subprocess
W = json.load(open("words_f.json"))
def dur(i): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"audio/s{i:02d}_f.mp3"],capture_output=True,text=True).stdout)
def ts(x):
    ms=int(round(x*1000)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
out=[]; off=0.0; n=1
for i in range(13):
    ws=[w for w in W[f"s{i:02d}"] if w[0].strip() and not re.fullmatch(r"\[[^\]]*\]", w[0].strip())]
    cue=[]
    for k,w in enumerate(ws):
        cue.append(w)
        if re.search(r"[.?!:]\"?$", w[0]) or len(cue)>=10 or (len(cue)>=6 and w[0].endswith(",")) or k==len(ws)-1:
            out.append(f"{n}\n{ts(off+cue[0][1])} --> {ts(off+cue[-1][2]+0.15)}\n{' '.join(x[0] for x in cue)}\n"); n+=1; cue=[]
    off += math.ceil((dur(i)+0.5)*25)/25
cues=[c.split("\n",2) for c in out]
def sec(t): h,m,r=t.split(":"); a,b=r.split(","); return int(h)*3600+int(m)*60+int(a)+int(b)/1000
for j in range(len(cues)-1):
    a,b=cues[j][1].split(" --> "); nx=cues[j+1][1].split(" --> ")[0]
    if sec(b)>sec(nx)-0.02: cues[j][1]=f"{a} --> {ts(sec(nx)-0.02)}"
out=["\n".join(c) for c in cues]
open("A_Day_in_the_Life_of_a_Medieval_Knight.srt","w").write("\n".join(out))
print(n-1,"cues, total",round(off,1))
