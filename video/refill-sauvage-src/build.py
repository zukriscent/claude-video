"""Concat segments and add Malay captions + end card. Writes an ffmpeg filter script and runs it."""
import os, subprocess, sys

E = os.path.dirname(os.path.abspath(__file__))
SEG = os.environ.get("SEG_DIR", os.path.join(E, "seg"))
TXT = os.path.join(E, "txt")
os.makedirs(TXT, exist_ok=True)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(E, "out.mp4")

segs = sorted(f for f in os.listdir(SEG) if f.endswith(".mp4"))
durs = [float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(SEG, f)]).strip())
    for f in segs]
starts = [sum(durs[:i]) for i in range(len(durs))]
total = sum(durs)
S = lambda n: starts[n - 1]          # start of segment n (1-based)
EN = lambda n: starts[n - 1] + durs[n - 1]

BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"

# (text, start, end, font, size, y, style)
caps = [
    ("REFILL SAUVAGE DIOR", 0.15, EN(2), BOLD, 74, 330, "title"),
    ("Eau de Parfum  •  Refill 300ml", 0.45, EN(2), SEMI, 44, 430, "sub"),
    ("Unboxing refill 300ml", S(3), EN(3), BOLD, 64, 340, "cap"),
    ("Botol refill 300ml", S(4), EN(4), BOLD, 64, 340, "cap"),
    ("Buka spray botol", S(5), EN(6), BOLD, 64, 340, "cap"),
    ("Pasang refill atas botol", S(7), EN(7), BOLD, 64, 340, "cap"),
    ("Refill terus dari botol", S(8), EN(8), BOLD, 64, 340, "cap"),
    ("Tunggu sampai penuh...", S(9), EN(9), BOLD, 64, 340, "cap"),
    ("(dipercepatkan 10x)", S(9) + 0.2, EN(9), SEMI, 38, 430, "sub"),
    ("Siap! Pasang semula spray", S(10), EN(11), BOLD, 64, 340, "cap"),
    ("Penuh macam baru", S(12), EN(12), BOLD, 64, 340, "cap"),
    # end card
    ("ZZ SCENT", S(13) + 0.3, total, BOLD, 130, 790, "title"),
    ("Refill & Decant Perfume", S(13) + 0.6, total, SEMI, 56, 950, "sub"),
    ("DM untuk order", S(13) + 0.9, total, BOLD, 58, 1075, "pill"),
]

def alpha(a, b, f=0.25):
    return f"if(lt(t,{a:.3f}),0,if(lt(t,{a+f:.3f}),(t-{a:.3f})/{f},if(lt(t,{b-f:.3f}),1,max(0,({b:.3f}-t)/{f}))))"

parts = []
inputs = "".join(f"[{i}:v]" for i in range(len(segs)))
parts.append(f"{inputs}concat=n={len(segs)}:v=1:a=0[v0]")
# end card: darken lower part during last segment
s13 = S(13)
parts.append(
    f"[v0]drawbox=x=0:y=0:w=iw:h=ih:color=black@0.5:t=fill:enable='gte(t,{s13+0.2:.3f})'[v1]")
cur = "v1"
for i, (text, a, b, font, size, y, style) in enumerate(caps):
    tf = os.path.join(TXT, f"{i:02d}.txt")
    with open(tf, "w") as fh:
        fh.write(text)
    common = (f"fontfile={font}:textfile={tf}:fontsize={size}:x=(w-text_w)/2:y={y}:"
              f"alpha='{alpha(a, b)}':enable='between(t,{a:.3f},{b:.3f})'")
    if style == "pill":
        st = "fontcolor=black:box=1:boxcolor=white@0.95:boxborderw=26"
    elif style == "sub":
        st = "fontcolor=white:shadowcolor=black@0.85:shadowx=2:shadowy=3:borderw=2:bordercolor=black@0.6"
    else:
        st = "fontcolor=white:shadowcolor=black@0.85:shadowx=3:shadowy=4:borderw=3:bordercolor=black@0.7"
    nxt = f"t{i}"
    parts.append(f"[{cur}]drawtext={common}:{st}[{nxt}]")
    cur = nxt
# gentle fade in/out of the whole video
parts.append(f"[{cur}]fade=t=in:st=0:d=0.3,fade=t=out:st={total-0.6:.3f}:d=0.6,format=yuv420p[vout]")

script = os.path.join(E, "filter.txt")
with open(script, "w") as fh:
    fh.write(";\n".join(parts))

cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
for f in segs:
    cmd += ["-i", os.path.join(SEG, f)]
cmd += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=44100:cl=stereo",
        "-filter_complex_script", script, "-map", "[vout]", "-map", f"{len(segs)}:a",
        "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-profile:v", "high", "-r", "30",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print("total", round(total, 2), "->", OUT)
for i, (s, d) in enumerate(zip(starts, durs), 1):
    print(f"seg{i:02d} {s:6.2f}-{s+d:6.2f}")
