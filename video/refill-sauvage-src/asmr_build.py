"""Concat ASMR segments (video+audio), add captions/end card, master ASMR audio to ~-16 LUFS."""
import json, os, re, subprocess, sys

E = os.path.dirname(os.path.abspath(__file__))
SEG = os.path.join(E, "seg_asmr")
TXT = os.path.join(E, "txt_asmr")
os.makedirs(TXT, exist_ok=True)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(E, "out_asmr.mp4")
TMP = os.path.join(E, "tmp_asmr.mp4")

meta = json.load(open(os.path.join(E, "segments_asmr.json")))
starts, t = {}, 0.0
for m in meta:
    starts[m["label"]] = (t, t + m["dur"])
    t += m["dur"]
total = t
S = lambda l: starts[l][0]
EN = lambda l: starts[l][1]

BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FONTS = os.path.join(os.path.dirname(E), "fonts")
SERIF = os.path.join(FONTS, "BodoniModa-700.ttf")      # free Didone serif, close to the Dior look
SERIF_R = os.path.join(FONTS, "BodoniModa-600.ttf")
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
GRAD = os.path.join(E, "grad_top.png")
end_card = S("end") + 3.0
# liquid sound stops at ~157.8s in the source; mic segment starts at 148.5s
FULL = 157.8 - 148.5
# title shows over the spray opener + the first hand-held shot
TITLE_END = EN("hook")

caps = [
    ("D\u2009I\u2009O\u2009R", 0.15, TITLE_END, SERIF, 150, 250, "lux4"),
    ("Sauvage EDP", 0.45, TITLE_END, SERIF_R, 84, 430, "lux3"),
    ("REFILL  300ML", 0.75, TITLE_END, INTER_B, 42, 575, "lux3"),
    # order info during unboxing
    ("ORDER REFILL 300ML", S("asmr_wrap") + 0.3, EN("asmr_pouch"), INTER_B, 42, 300, "lux3"),
    ("018-287 2988", S("asmr_wrap") + 0.6, EN("asmr_pouch"), SERIF, 96, 360, "lux4"),
    # decant order info while the bottle is refilling
    ("ORDER DECANT 5ML / 10ML", S("asmr_flow") + 0.3, EN("asmr_mic_fill"), INTER_B, 42, 300, "lux3"),
    ("018-287 2988", S("asmr_flow") + 0.6, EN("asmr_mic_fill"), SERIF, 96, 360, "lux4"),
    ("ZZ SCENT", end_card + 0.3, total, BOLD, 130, 790, "title"),
    ("Refill & Decant Perfume", end_card + 0.6, total, SEMI, 56, 950, "sub"),
    ("DM untuk order", end_card + 0.9, total, BOLD, 58, 1075, "pill"),
]


def alpha(a, b, f=0.25):
    return f"if(lt(t,{a:.3f}),0,if(lt(t,{a+f:.3f}),(t-{a:.3f})/{f},if(lt(t,{b-f:.3f}),1,max(0,({b:.3f}-t)/{f}))))"


n = len(meta)
parts = ["".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v0][a0]",
         f"[{n}:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st={TITLE_END-0.4:.3f}:d=0.4:alpha=1[g]",
         f"[v0][g]overlay=0:0:enable='lte(t,{TITLE_END:.3f})'[vg]",
         f"[vg]drawbox=x=(iw-266)/2:y=542:w=266:h=8:color=black:t=fill:enable='between(t,0.75,{TITLE_END-0.25:.3f})',"
         f"drawbox=x=(iw-260)/2:y=545:w=260:h=3:color=white:t=fill:enable='between(t,0.75,{TITLE_END-0.25:.3f})',"
         f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.5:t=fill:enable='gte(t,{end_card+0.1:.3f})'[v1]"]
cur = "v1"
for i, (text, a, b, font, size, y, style) in enumerate(caps):
    tf = os.path.join(TXT, f"{i:02d}.txt")
    open(tf, "w", encoding="utf-8").write(text)
    common = (f"fontfile={font}:textfile={tf}:fontsize={size}:x=(w-text_w)/2:y={y}:"
              f"alpha='{alpha(a, b)}':enable='between(t,{a:.3f},{b:.3f})'")
    if style.startswith("lux"):
        st = f"fontcolor=white:borderw={style[3:]}:bordercolor=black:shadowcolor=black@0.5:shadowx=0:shadowy=5"
    elif style == "pill":
        st = "fontcolor=black:box=1:boxcolor=white@0.95:boxborderw=26"
    elif style == "sub":
        st = "fontcolor=white:shadowcolor=black@0.85:shadowx=2:shadowy=3:borderw=2:bordercolor=black@0.6"
    else:
        st = "fontcolor=white:shadowcolor=black@0.85:shadowx=3:shadowy=4:borderw=3:bordercolor=black@0.7"
    parts.append(f"[{cur}]drawtext={common}:{st}[t{i}]")
    cur = f"t{i}"
parts.append(f"[{cur}]fade=t=in:st=0:d=0.3,fade=t=out:st={total-0.6:.3f}:d=0.6,format=yuv420p[vout]")
# ASMR audio: cut rumble, light denoise, tame thuds, lift quiet detail
parts.append("[a0]highpass=f=90,lowpass=f=16000,afftdn=nr=8:nf=-62,"
             "acompressor=threshold=-34dB:ratio=3:attack=4:release=120:makeup=1,"
             "alimiter=limit=0.5:attack=2:release=60:level=false,"
             f"afade=t=out:st={total-0.6:.3f}:d=0.6[aout]")
script = os.path.join(E, "filter_asmr.txt")
open(script, "w").write(";\n".join(parts))

cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
for m in meta:
    cmd += ["-i", os.path.join(SEG, m["file"])]
cmd += ["-loop", "1", "-t", f"{total:.3f}", "-framerate", "30", "-i", GRAD]
cmd += ["-filter_complex_script", script, "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-profile:v", "high", "-r", "30",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "pcm_s16le", TMP.replace(".mp4", ".mov")]
subprocess.run(cmd, check=True)
TMPM = TMP.replace(".mp4", ".mov")

# measure loudness, then apply linear gain to hit -16 LUFS with a true-peak-ish limiter
r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", TMPM, "-map", "0:a", "-af", "ebur128=peak=true",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
gain = -16.0 - I
print(f"measured {I:.1f} LUFS -> gain {gain:+.1f} dB")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", TMPM, "-map", "0:v", "-map", "0:a",
                "-c:v", "copy", "-af", f"volume={gain:.2f}dB,alimiter=limit=0.72:attack=1:release=50:level=false",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", OUT, "-map", "0:a", "-af", "ebur128=peak=true",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
print("final", re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1], "LUFS, peak", re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
print("total", round(total, 2), "->", OUT)
for m in meta:
    a, b = starts[m["label"]]
    print(f"{a:6.2f}-{b:6.2f} {m['label']}{'  [ASMR 1x]' if m['asmr'] else ''}")
