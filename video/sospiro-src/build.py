#!/usr/bin/env python3
"""ZZ Scent - Sospiro Vibrato: unbox -> decant -> pack (75s).
Gaya ikut RESEPI rujukan (video/rujukan-baru/RESEPI.md) + gaya biasa ZZ Scent:
tajuk serif pada frame pertama, info order masa decant, end card. TIADA HARGA.

Usage: build.py RAW_DIR OUT_DIR
RAW_DIR mesti ada raw1_164118.mp4 raw2_164333.mp4 raw3_164557.mp4 raw4_164624.mp4
(footage asal 4K dari Google Drive, 5 Dis 2026).
"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

RAW, OUT = sys.argv[1], sys.argv[2]
SEG = os.path.join(OUT, "seg")
TXT = os.path.join(OUT, "txt")
os.makedirs(SEG, exist_ok=True)
os.makedirs(TXT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "fonts")
SERIF = os.path.join(FONTS, "BodoniModa-700.ttf")
SERIF_R = os.path.join(FONTS, "BodoniModa-600.ttf")
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
TARGET = 75.0
PHONE = "018-287 2988"

SRC = {1: "raw1_164118.mp4", 2: "raw2_164333.mp4", 3: "raw3_164557.mp4", 4: "raw4_164624.mp4"}

# (label, sumber, mula, durasi, flags)
# Label AWB J&T pelanggan (nama/alamat/telefon) ada atas meja, bawah kiri frame,
# dalam footage raw3/raw4. Tiada blur (buruk): shot yang nampak label di-crop
# (zoom dari 4K, tiada hilang kualiti) supaya label keluar dari frame.
# "crop:x,y,w,h" dalam koordinat 1080x1920, nisbah 9:16.
# Jangan guna raw4 58-60s (close-up label AWB).
CUTS = [
    # --- unboxing ---
    ("hook",       1, 0.0, 3.5, ""),     # kotak depan kamera + TAJUK
    ("tear1",      1, 5.0, 3.0, ""),     # koyak plastik
    ("peel",       1, 13.0, 2.5, ""),
    ("pull",       1, 21.0, 2.0, ""),
    ("drop",       1, 24.0, 2.0, ""),    # plastik jatuh
    ("clean",      1, 26.5, 2.0, ""),    # kotak bersih
    ("seal1a",     1, 43.0, 2.0, ""),    # seal emas sisi 1: mula koyak
    ("seal1b",     1, 52.0, 2.5, ""),    # seal sisi 1 terangkat
    ("seal2a",     1, 66.0, 2.5, ""),    # seal emas sisi 2 close
    ("seal2b",     1, 72.5, 2.5, ""),    # seal sisi 2 koyak
    ("inner",      1, 80.5, 2.5, ""),    # kotak dalam corak SOSPIRO
    ("reveal",     1, 85.5, 3.5, ""),    # angkat penutup, bottle muncul
    ("hand",       1, 93.0, 2.5, ""),
    ("hero",       1, 104.0, 3.5, ""),   # hero bottle close
    ("onbox",      1, 112.0, 3.1, ""),
    # --- decant ---
    ("syr_in",     2, 5.5, 2.0, ""),
    ("draw",       2, 8.5, 2.5, ""),
    ("to_vial",    2, 19.5, 3.0, ""),
    ("fill",       2, 22.5, 3.5, ""),    # perfume masuk vial
    ("vcap",       2, 38.5, 2.0, ""),
    ("vdone",      2, 43.5, 2.5, ""),
    ("label",      3, 2.5, 3.0, "crop:400,600,680,1209"), # label ZZ Scent pada vial
    ("stand",      3, 9.5, 2.5, "crop:500,820,580,1031"),  # close-up vial
    # --- packing ---
    # Full frame, tiada zoom: hanya bahagian yang label AWB tertutup
    # (bubble mailer 15-19s, kotak 23.5-26.5s, polymailer 42.75-48s).
    ("bubble",     4, 15.4, 3.9, ""),    # sarung masuk bubble mailer
    ("box",        4, 23.5, 3.0, ""),    # bubble mailer dalam kotak
    ("poly",       4, 42.75, 2.5, ""),   # masuk polymailer
    ("seal",       4, 45.5, 2.5, ""),
    ("end",        4, 61.0, 1.75, ""),   # bottle + kotak + logo (end card)
]

GRADE = (
    "scale=1080:1920:flags=lanczos,fps=30,"
    "eq=contrast=1.08:saturation=1.12:gamma=0.97,"
    "colorbalance=rm=0.03:bm=-0.03:rh=0.02:bh=-0.02,"
    "unsharp=5:5:0.6:5:5:0.0"
)


def cut(i_c):
    i, (label, src, ss, dur, flags) = i_c
    out = os.path.join(SEG, f"{i:02d}_{label}.mov")
    vf = GRADE
    if flags.startswith("crop:"):
        x, y, w, h = (int(v) * 2 for v in flags[5:].split(","))  # sumber 2160x3840
        vf = f"crop={w}:{h}:{x}:{y}," + GRADE
    fade = f"afade=t=in:d=0.02,afade=t=out:st={dur-0.03:.3f}:d=0.03"
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{ss}", "-t", f"{dur}",
        "-i", os.path.join(RAW, SRC[src]),
        "-vf", vf, "-frames:v", str(round(dur * 30)),
        "-af", f"aresample=48000,{fade},atrim=0:{dur}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
        "-c:a", "pcm_s16le", "-ac", "2", out,
    ], check=True)
    return out


with ThreadPoolExecutor(4) as ex:
    segs = list(ex.map(cut, enumerate(CUTS)))

# timeline
starts, t = {}, 0.0
for label, _, _, dur, _ in CUTS:
    starts[label] = (t, t + dur)
    t += dur
cut_total = t
pad = max(0.0, TARGET - cut_total)  # freeze frame akhir untuk cukupkan 75s
total = cut_total + pad
S = lambda l: starts[l][0]
EN = lambda l: starts[l][1]
TITLE_END = EN("hook")
END_CARD = S("end") - 0.2

# gradient gelap atas untuk tajuk
grad = os.path.join(OUT, "grad_top.png")
g = Image.new("RGBA", (1080, 900))
for yy in range(900):
    a = int(200 * (1 - yy / 900) ** 1.6)
    for xx in range(1080):
        g.putpixel((xx, yy), (0, 0, 0, a))
g.save(grad)

caps = [
    ("S\u2009O\u2009S\u2009P\u2009I\u2009R\u2009O", -0.3, TITLE_END, SERIF, 140, 250, "lux4"),
    ("Vibrato", -0.3, TITLE_END, SERIF_R, 96, 425, "lux3"),
    ("EAU DE PARFUM", -0.3, TITLE_END, INTER_B, 42, 585, "lux3"),
    # info order masa decant (tiada harga)
    ("ORDER DECANT 5ML / 10ML", S("syr_in") + 0.3, EN("fill"), INTER_B, 42, 300, "lux3"),
    (PHONE, S("syr_in") + 0.6, EN("fill"), SERIF, 96, 360, "lux4"),
    # end card
    ("ZZ SCENT", END_CARD + 0.3, total, BOLD, 130, 790, "title"),
    ("Refill & Decant Perfume", END_CARD + 0.6, total, SEMI, 56, 950, "sub"),
    ("DM untuk order", END_CARD + 0.9, total, BOLD, 58, 1075, "pill"),
]


def alpha(a, b, f=0.25):
    return (f"if(lt(t,{a:.3f}),0,if(lt(t,{a+f:.3f}),(t-{a:.3f})/{f},"
            f"if(lt(t,{b-f:.3f}),1,max(0,({b:.3f}-t)/{f}))))")


n = len(segs)
parts = [
    "".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]",
    f"[vc]tpad=stop_mode=clone:stop_duration={pad:.3f}[v0]",
    f"[{n}:v]format=rgba,fade=t=out:st={TITLE_END-0.4:.3f}:d=0.4:alpha=1[g]",
    f"[v0][g]overlay=0:0:enable='lte(t,{TITLE_END:.3f})'[vg]",
    f"[vg]drawbox=x=(iw-266)/2:y=552:w=266:h=8:color=black:t=fill:enable='between(t,0,{TITLE_END-0.25:.3f})',"
    f"drawbox=x=(iw-260)/2:y=555:w=260:h=3:color=white:t=fill:enable='between(t,0,{TITLE_END-0.25:.3f})',"
    f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.5:t=fill:enable='gte(t,{END_CARD+0.1:.3f})'[v1]",
]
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
parts.append(f"[{cur}]fade=t=out:st={total-0.6:.3f}:d=0.6,format=yuv420p[vout]")
# ASMR: buang bass/dengung latar, kurangkan noise, naikkan bunyi halus
parts.append(f"[ac]apad=whole_dur={total:.3f},highpass=f=180,lowpass=f=16000,afftdn=nr=12:nf=-40,"
             "acompressor=threshold=-30dB:ratio=3:attack=5:release=100:makeup=1,"
             f"afade=t=out:st={total-0.6:.3f}:d=0.6[aout]")
script = os.path.join(OUT, "filter.txt")
open(script, "w").write(";\n".join(parts))

tmp = os.path.join(OUT, "tmp.mov")
cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
for s in segs:
    cmd += ["-i", s]
cmd += ["-loop", "1", "-t", f"{total:.3f}", "-framerate", "30", "-i", grad,
        "-filter_complex_script", script, "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-r", "30",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "pcm_s16le", tmp]
subprocess.run(cmd, check=True)

# loudness -> ~-15 LUFS
r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", tmp, "-map", "0:a", "-af",
                    "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
gain = -15.0 - I
final = os.path.join(OUT, "zzscent-sospiro-vibrato-75s.mp4")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tmp, "-c:v", "copy",
                "-af", f"volume={gain:.2f}dB,alimiter=limit=0.6:attack=0.1:release=50:level=false,"
                "alimiter=limit=0.55:attack=0.1:release=20:level=false",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final], check=True)
print(f"loudness {I:.1f} -> gain {gain:+.1f} dB")
print(f"cuts {cut_total:.2f}s + freeze {pad:.2f}s = {total:.2f}s -> {final}")
for label, _, _, _, _ in CUTS:
    a, b = starts[label]
    print(f"{a:6.2f}-{b:6.2f} {label}")
