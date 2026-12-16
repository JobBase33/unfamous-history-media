"""Knight Shorts: Clyde voice at 1.15x, with free close-up crops."""
import json, subprocess, sys
sys.path.insert(0,"/home/user/shorts_v2")
from render3 import ts, chunks, shot_times, HDR, FONTDIR
K="/home/user/shorts_v4/knight"; SPEED=1.15
W=json.load(open(f"{K}/words.json"))
CTA="Follow for more\\Nunfamous history"
F=None
PLAN={
 "n1_crane":("Knights needed a CRANE\nto get on a horse?",[("","k_crane",F),("a full suit","k_sheet",(0.5,0.5,0.6)),("scientists","k_lab",F),("so where","k_crane",(0.4,0.35,0.55)),("a nineteen","k_film",F),("real knights","k_mount",F)]),
 "n2_fine":("Some men PAID\nto NOT be knights?",[("","k_fine",F),("by the fourteen","k_sheet",(0.5,0.5,0.6)),("unpaid jobs","k_sheet",(0.83,0.5,0.6)),("so the crown","k_fine",(0.75,0.5,0.55)),("if your land","k_fine",F),("plenty of men","k_fine",(0.3,0.5,0.6))]),
 "n3_goose":("Monks said a goose\nwas a FISH?",[("","k_goose",F),("the church banned","k_goose",(0.28,0.45,0.6)),("fish was allowed","k_goose",(0.75,0.45,0.6)),("so in eleven","k_goose",F),("the barnacle goose","k_goose",(0.5,0.55,0.5)),("it's a goose","k_goose",F)]),
 "n4_foot":("Knights LEFT their\nhorses behind?",[("","k_foot",F),("at agincourt","k_foot",(0.65,0.45,0.6)),("the field was","k_foot",(0.72,0.7,0.55)),("so what did","k_foot",(0.15,0.35,0.5)),("they got off","k_foot",(0.35,0.5,0.6)),("mounted charges","k_mount",F)]),
 "n5_ransom":("Captured knights were\nworth MORE alive?",[("","k_foot",F),("his family paid","k_fine",(0.3,0.5,0.6)),("at agincourt","k_ransom",F),("twenty-five years","k_ransom",(0.4,0.4,0.5)),("he passed","k_ransom",(0.75,0.5,0.55)),("being kidnapped","k_ransom",F)]),
 "n6_hawks":("Your RANK decided\nyour BIRD?",[("","k_hawks",F),("a book printed","k_sheet",(0.83,0.5,0.6)),("an eagle","k_hawks",(0.14,0.45,0.5)),("a falcon","k_hawks",(0.38,0.45,0.5)),("a merlin","k_hawks",(0.62,0.45,0.5)),("for a knave","k_hawks",(0.86,0.5,0.45)),("today it's","k_hawks",F)]),
 "n7_shoes":("A LAW about the\nlength of your SHOES?",[("","k_shoes",F),("fashion went","k_sheet",(0.17,0.5,0.6)),("the longer","k_sheet",(0.5,0.75,0.5)),("so what did","k_shoes",(0.35,0.6,0.55)),("it banned","k_shoes",F),("and men below","k_shoes",(0.6,0.45,0.55)),("parliament had seen","k_shoes",(0.15,0.5,0.45))]),
 "n8_malory":("The greatest knight book\nwas written in PRISON?",[("","k_malory",F),("le morte","k_malory",(0.62,0.22,0.4)),("it was finished","k_malory",(0.4,0.6,0.55)),("so what was","k_malory",(0.82,0.4,0.45)),("he'd been","k_malory",F),("so one of","k_malory",(0.4,0.55,0.6))]),
}
def cropf(c):
    if not c: return ""
    cx,cy,f=c; x=min(max(cx-f/2,0),1-f); y=min(max(cy-f/2,0),1-f)
    return f"crop=iw*{f}:ih*{f}:iw*{x:.3f}:ih*{y:.3f},"
def make(name):
    hook,plan=PLAN[name]
    a=f"{K}/audio/{name}_115.m4a"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{K}/audio/{name}.mp3","-af",f"atempo={SPEED}","-c:a","aac","-b:a","192k",a],check=True)
    ws=[[w["text"],w["start"]/SPEED,w["end"]/SPEED] for w in W[name] if w["text"].strip()]
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",a]))+0.6
    pz=[w for w in ws if w[0].startswith("[")]
    after=[w for w in ws if pz and w[1]>pz[0][2]-0.01 and not w[0].startswith("[")]
    ans=after[0][1] if after else dur*0.65
    ev=[f"Dialogue: 0,{ts(0)},{ts(ans)},Hook,,0,0,0,,{{\\pos(540,400)}}{hook.replace(chr(10),'\\N')}"]
    for s,e,t in chunks(ws): ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\pos(540,1470)}}{t}")
    ev.append(f"Dialogue: 0,{ts(dur-3.0)},{ts(dur)},CTA,,0,0,0,,{{\\pos(540,400)}}{CTA}")
    ass=f"{K}/out/{name}.ass"; open(ass,"w").write(HDR+"\n".join(ev)+"\n")
    sh=shot_times(ws,[(an,im) for an,im,_ in plan]); crops=[c for _,_,c in plan]; ins=[]; fl=""
    for i,(t,im) in enumerate(sh):
        d=(sh[i+1][0] if i+1<len(sh) else dur)-t; n=max(1,int(round(d*30)))
        ins+=["-loop","1","-t",f"{d+0.1:.3f}","-i",f"{K}/img/{im}.png"]
        z=f"'1+0.10*on/{n}'" if i%2==0 else f"'1.10-0.10*on/{n}'"
        fl+=f"[{i}:v]{cropf(crops[i])}scale=3840:2160,zoompan=z={z}:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1920x1080:fps=30,trim=end_frame={n},setpts=PTS-STARTPTS[s{i}];"
    k=len(sh)
    fl+="".join(f"[s{i}]" for i in range(k))+f"concat=n={k}:v=1:a=0,split[a][b];"
    fl+=("[a]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.18[bg];[b]scale=1080:-2[fg];"
         f"[bg][fg]overlay=0:(H-h)/2,ass={ass}:fontsdir={FONTDIR}[v]")
    ins+=["-i",a]
    subprocess.run(["ffmpeg","-y","-loglevel","error",*ins,"-filter_complex",fl,"-map","[v]","-map",f"{k}:a",
      "-af",f"apad,atrim=0:{dur:.3f},afade=t=out:st={dur-0.3:.2f}:d=0.3","-t",f"{dur:.3f}",
      "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",
      f"{K}/out/{name}.mp4"],check=True)
    print(name,round(dur,1),"answer@",round(ans,1),[round(x[0],1) for x in sh],flush=True)
if __name__=="__main__":
    names=sys.argv[1:] or list(PLAN)
    if names==["check"]:
        for n in PLAN:
            ws=[[w["text"],w["start"],w["end"]] for w in W[n] if w["text"].strip()]
            print(n,[round(x[0],1) for x in shot_times(ws,[(a,i) for a,i,_ in PLAN[n][1]])])
    else:
        for n in names: make(n)
