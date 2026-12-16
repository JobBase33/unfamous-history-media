"""Video 2 renderer: full-frame house-style images, slow Ken Burns moves, soft cross-fades, captions.

python3 render_v2.py            render all scenes and join them
python3 render_v2.py 3 4        render only these scenes
python3 render_v2.py still N T  save one frame
"""
import math, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image

sys.path.insert(0, "/home/user/video1")  # fonts and caption code live in video1
from render import draw_label, ease
from shots import S, AUDIO

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(ROOT, "img")
OUT = os.path.join(ROOT, "shots")
OW, OH, FPS, GAP, XF = 1920, 1080, 25, 0.5, 0.45
os.makedirs(OUT, exist_ok=True)


@lru_cache(maxsize=6)
def picture(name):
    return Image.open(os.path.join(IMG, name + ".png")).convert("RGB").resize((2560, 1440), Image.LANCZOS)


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def view(shot, u):
    """Frame of one shot at progress u (0..1) along its camera move."""
    im = picture(shot.get("ref") or shot["id"])
    # House rule: stills only. The whole picture, held still: no zoom, crop or pan, whatever "cam" says.
    z0 = z1 = 1.0
    fx0 = fy0 = fx1 = fy1 = 0.5
    k = smooth(u)
    z = z0 + (z1 - z0) * k
    fx, fy = fx0 + (fx1 - fx0) * k, fy0 + (fy1 - fy0) * k
    W, H = im.size
    cw, ch = W / z, H / z
    cx = min(max(fx * W, cw / 2), W - cw / 2)
    cy = min(max(fy * H, ch / 2), H - ch / 2)
    return im.transform((OW, OH), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BILINEAR)


def duration(n):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          os.path.join(ROOT, "audio", AUDIO[n])], capture_output=True, text=True)
    return float(out.stdout.strip()) + GAP


def frame_at(n, t, total):
    shots = S[n]
    idx = max(i for i, s in enumerate(shots) if t >= s["t"] or i == 0)
    shot = shots[idx]
    t0 = shot["t"]
    t1 = shots[idx + 1]["t"] if idx + 1 < len(shots) else total
    frame = view(shot, (t - t0) / max(0.01, t1 - t0))

    # cross-fade into the next shot
    if idx + 1 < len(shots) and t > t1 - XF:
        a = smooth((t - (t1 - XF)) / XF)
        frame = Image.blend(frame, view(shots[idx + 1], 0.0), a)

    frame = frame.convert("RGBA")
    for text, lt, until, pos, style in shot.get("labels", []):
        lab = dict(text=text, t=t0 + lt, pos=pos, style=style)
        if until is not None:
            lab["until"] = t0 + until
        draw_label(frame, lab, t, t1 - 0.05)

    fade = min(1.0, t / 0.35, (total - t) / 0.4)
    if fade < 1:
        frame = Image.blend(Image.new("RGBA", frame.size, (0, 0, 0, 255)), frame, max(0.0, fade))
    return frame.convert("RGB")


def render_scene(n):
    total = duration(n)
    nf = int(math.ceil(total * FPS))
    out = os.path.join(OUT, f"scene{n:02d}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
           "-i", os.path.join(ROOT, "audio", AUDIO[n]), "-af", f"apad=pad_dur={GAP}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", f"{nf / FPS:.3f}", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(nf):
        p.stdin.write(frame_at(n, k / FPS, total).tobytes())
    p.stdin.close()
    p.wait()
    return out


def join(files):
    lst = os.path.join(OUT, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{x}'\n" for x in files)
    final = os.path.join(ROOT, "A_Day_in_the_Life_of_a_Medieval_Knight.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", "-movflags", "+faststart", final], check=True)
    return final


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "still":
        n, t = int(a[1]), float(a[2])
        frame_at(n, t, duration(n)).save(os.path.join(OUT, f"still_{n:02d}_{t:05.1f}.jpg"), quality=85)
    elif a:
        for x in a:
            print(render_scene(int(x)))
    else:
        with Pool(4) as pool:
            files = pool.map(render_scene, sorted(S))
        print(join(files))
