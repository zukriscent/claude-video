#!/usr/bin/env python3
"""ZZ Scent - Sospiro Vibrato, versi PENUH (unbox -> decant -> packing -> tampal label).
Step by step, semua shot disambung dengan crossfade (xfade + acrossfade). Tiada zoom,
tiada blur, tiada harga, tiada part stiker vial dan tiada part spray.

Usage: build_full.py RAW_DIR OUT_DIR
RAW_DIR mesti ada raw1_164118.mp4 raw2_164333.mp4 raw4_164624.mp4
(footage asal 4K 60fps dari Google Drive, 5 Dis 2026).
"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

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
PHONE = "018-287 2988"
END_HOLD = 2.0  # freeze frame akhir untuk end card

SRC = {1: "raw1_164118.mp4", 2: "raw2_164333.mp4", 4: "raw4_164624.mp4"}
XF = 0.4      # crossfade biasa
XF_SEC = 0.7  # crossfade antara bahagian (unbox -> decant -> packing)

# (label, sumber, mula, durasi sumber, laju, crossfade ke shot seterusnya)
# laju < 1 = slow motion (sumber 60fps, jadi tetap licin).
#
# PRIVASI: label AWB J&T pelanggan (nama/alamat/telefon) ada atas meja dan
# ditampal pada parcel dalam raw4. Hanya guna masa yang label tertutup / tak
# boleh dibaca (disemak frame demi frame pada saiz output):
#   selamat: 2.0-4.5, 8.5-9.8, 15.4-19.3, 23.5-26.5, 27.5-33.5, 42.75-48.0,
#            52.4-53.5 (kertas backing), 56.88-57.25 (lengan tutup label),
#            59.6-62.75 (parcel diangkat, sisi belakang)
#   JANGAN: 10-13, 34.7-42, 48-52.3, 53.6-56.8, 57.3-59.5 (label boleh dibaca)
CUTS = [
    # --- 1. unboxing (raw1) ---
    ("hook",    1,   0.0, 4.5, 1.0, XF),   # kotak depan/belakang + TAJUK
    ("tear",    1,   5.0, 4.0, 1.0, XF),   # koyak plastik
    ("peel",    1,  12.5, 3.5, 1.0, XF),
    ("pull",    1,  21.0, 7.5, 1.0, XF),   # tarik plastik keluar, kotak bersih
    ("seal1a",  1,  31.0, 3.0, 1.0, XF),   # seal emas sisi 1
    ("seal1b",  1,  43.0, 3.0, 1.0, XF),
    ("seal1c",  1,  51.5, 3.5, 1.0, XF),   # seal sisi 1 tercabut
    ("turn",    1,  56.0, 2.0, 1.0, XF),   # pusing kotak
    ("seal2a",  1,  58.0, 3.0, 1.0, XF),   # seal emas sisi 2
    ("seal2b",  1,  66.0, 3.0, 1.0, XF),
    ("seal2c",  1,  72.5, 3.5, 1.0, XF),
    ("seal2d",  1,  77.0, 3.0, 1.0, XF),
    ("inner",   1,  80.5, 3.5, 1.0, XF),   # kotak dalam corak SOSPIRO
    ("reveal",  1,  85.0, 7.5, 1.0, XF),   # angkat penutup, ambil botol
    ("show",    1,  93.0, 4.0, 1.0, XF),   # tunjuk botol
    ("hero",    1, 104.0, 4.5, 1.0, XF),
    ("onbox",   1, 110.0, 5.0, 1.0, XF_SEC),
    # --- 2. decant ke botol 10ml (raw2) ---
    ("open",    2,   0.5, 4.0, 1.0, XF),   # buka cap botol original
    ("syr_in",  2,   5.0, 4.0, 1.0, XF),   # syringe masuk
    ("draw",    2,  12.0, 4.0, 1.0, XF),   # sedut perfume
    ("to_vial", 2,  17.5, 5.0, 1.0, XF),   # bawa ke botol 10ml
    ("fill",    2,  22.5, 4.5, 1.0, XF_SEC),  # perfume masuk botol 10ml
    # --- 3. packing (raw4) ---
    ("sleeve",  4,   2.0, 2.5, 1.0, XF),   # botol masuk sarung
    ("sleeve2", 4,   8.5, 1.3, 1.0, XF),
    ("bubble",  4,  15.4, 3.9, 1.0, XF),   # masuk bubble wrap hitam
    ("box",     4,  23.5, 3.0, 1.0, XF),   # masuk kotak
    ("close",   4,  27.5, 6.0, 1.0, XF),   # tutup kotak
    ("poly",    4, 42.75, 5.25, 1.0, 0.3), # masuk parcel + seal
    ("label",   4,  52.4, 1.1, 0.6, 0.3),  # kopek label (slow-mo)
    ("press",   4, 56.88, 0.37, 0.5, 0.25),  # tampal & tekan label (slow-mo)
    ("end",     4,  59.6, 3.15, 1.0, 0.0), # angkat parcel -> botol + logo (end card)
]

GRADE = (
    "scale=1080:1920:flags=lanczos,fps=30,"
    "eq=contrast=1.08:saturation=1.12:gamma=0.97,"
    "colorbalance=rm=0.03:bm=-0.03:rh=0.02:bh=-0.02,"
    "unsharp=5:5:0.6:5:5:0.0"
)


def out_len(c):
    return round(c[3] / c[4] * 30) / 30


def cut(i_c):
    i, c = i_c
    label, src, ss, dur, speed, _ = c
    od = out_len(c)
    out = os.path.join(SEG, f"{i:02d}_{label}.mov")
    if os.path.exists(out):  # guna semula segmen yang dah dirender
        return out
    vf = (f"setpts=PTS/{speed}," if speed != 1 else "") + GRADE + ",settb=1/30"
    af = "aresample=48000" + (f",atempo={speed}" if speed != 1 else "")
    af += f",afade=t=in:d=0.02,afade=t=out:st={od-0.03:.3f}:d=0.03,atrim=0:{od:.4f},asetpts=N/SR/TB"
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{ss}", "-t", f"{dur + 0.1}",
        "-i", os.path.join(RAW, SRC[src]),
        "-vf", vf, "-frames:v", str(round(od * 30)), "-af", af,
        "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
        "-c:a", "pcm_s16le", "-ac", "2", out,
    ], check=True)
    return out


with ThreadPoolExecutor(4) as ex:
    segs = list(ex.map(cut, enumerate(CUTS)))

# timeline dengan crossfade
starts, t = {}, 0.0
offsets = []
for k, c in enumerate(CUTS):
    L = out_len(c)
    starts[c[0]] = (t, t + L)
    if k < len(CUTS) - 1:
        t = t + L - c[5]
        offsets.append(t)
body = starts[CUTS[-1][0]][1]
total = body + END_HOLD
S = lambda l: starts[l][0]
EN = lambda l: starts[l][1]
TITLE_END = EN("hook") - 0.6
END_CARD = S("end") + 0.9

caps = [
    ("S\u2009O\u2009S\u2009P\u2009I\u2009R\u2009O", -0.3, TITLE_END, SERIF, 140, 250, "lux4"),
    ("Vibrato", -0.3, TITLE_END, SERIF_R, 96, 425, "lux3"),
    ("EAU DE PARFUM", -0.3, TITLE_END, INTER_B, 42, 585, "lux3"),
    # info order masa decant (tiada harga)
    ("ORDER DECANT 5ML / 10ML", S("syr_in") + 0.3, EN("fill") - 0.4, INTER_B, 42, 300, "lux3"),
    (PHONE, S("syr_in") + 0.6, EN("fill") - 0.4, SERIF, 96, 360, "lux4"),
    # end card
    ("ZZ SCENT", END_CARD + 0.3, total, BOLD, 130, 790, "title"),
    ("Refill & Decant Perfume", END_CARD + 0.6, total, SEMI, 56, 950, "sub"),
    ("DM untuk order", END_CARD + 0.9, total, BOLD, 58, 1075, "pill"),
]


def alpha(a, b, f=0.3):
    return (f"if(lt(t,{a:.3f}),0,if(lt(t,{a+f:.3f}),(t-{a:.3f})/{f},"
            f"if(lt(t,{b-f:.3f}),1,max(0,({b:.3f}-t)/{f}))))")


n = len(segs)
parts = []
vprev, aprev = "0:v", "0:a"
for k in range(1, n):
    d = CUTS[k - 1][5]
    vo, ao = f"vx{k}", f"ax{k}"
    parts.append(f"[{vprev}][{k}:v]xfade=transition=fade:duration={d}:offset={offsets[k-1]:.4f}[{vo}]")
    parts.append(f"[{aprev}][{k}:a]acrossfade=d={d}:c1=tri:c2=tri[{ao}]")
    vprev, aprev = vo, ao
parts += [
    # opening: TIADA gradient/latar hitam dan tiada fade dari hitam (client tak suka).
    # Tajuk terus atas footage, dibaca melalui outline + shadow teks sahaja.
    f"[{vprev}]tpad=stop_mode=clone:stop_duration={END_HOLD:.3f},"
    f"drawbox=x=(iw-260)/2:y=555:w=260:h=3:color=white:t=fill:enable='between(t,0,{TITLE_END-0.25:.3f})'[vb]",
    # end card: gelapkan perlahan-lahan (fade), bukan potong
    f"color=c=black:s=1080x1920:r=30:d={total:.3f},format=rgba,colorchannelmixer=aa=0.5,"
    f"fade=t=in:st={END_CARD:.3f}:d=0.5:alpha=1[dk]",
    f"[vb][dk]overlay=0:0[v1]",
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
parts.append(f"[{aprev}]apad=whole_dur={total:.3f},highpass=f=180,lowpass=f=16000,afftdn=nr=12:nf=-40,"
             "acompressor=threshold=-30dB:ratio=3:attack=5:release=100:makeup=1,"
             f"afade=t=out:st={total-0.6:.3f}:d=0.6,atrim=0:{total:.3f}[aout]")
script = os.path.join(OUT, "filter.txt")
open(script, "w").write(";\n".join(parts))

tmp = os.path.join(OUT, "tmp.mov")
cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
for s in segs:
    cmd += ["-i", s]
cmd += ["-filter_complex_script", script, "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-r", "30",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "pcm_s16le", tmp]
subprocess.run(cmd, check=True)

r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", tmp, "-map", "0:a", "-af",
                    "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
gain = -15.0 - I
final = os.path.join(OUT, "zzscent-sospiro-vibrato-full.mp4")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tmp,
                "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-maxrate", "6.5M", "-bufsize", "13M",
                "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-af", f"volume={gain:.2f}dB,alimiter=limit=0.6:attack=0.1:release=50:level=false,"
                "alimiter=limit=0.55:attack=0.1:release=20:level=false",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final], check=True)
print(f"loudness {I:.1f} -> gain {gain:+.1f} dB")
print(f"total {total:.2f}s -> {final}")
for c in CUTS:
    a, b = starts[c[0]]
    print(f"{a:7.2f}-{b:7.2f} {c[0]}")

# versi muzik tenang: buang bunyi asal, ganti muzik original (music.py)
wav = os.path.join(OUT, "music.wav")
subprocess.run([sys.executable, os.path.join(HERE, "music.py"), wav, f"{total:.3f}"], check=True)
final_m = os.path.join(OUT, "zzscent-sospiro-vibrato-full-muzik.mp4")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", final, "-i", wav,
                "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=7,aresample=48000",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final_m], check=True)
print(f"muzik -> {final_m}")
