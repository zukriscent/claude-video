#!/usr/bin/env python3
"""ZZ Scent - Sospiro Vibrato: unbox -> decant -> pack.
Edit ikut RESEPI rujukan (video/rujukan-baru/RESEPI.md):
jump cut laju, ASMR asli tanpa muzik, warm + kontras + tajam, 1080x1920 30fps.

Usage: build.py RAW_DIR OUT_DIR
RAW_DIR mesti ada raw1_164118.mp4 raw2_164333.mp4 raw3_164557.mp4 raw4_164624.mp4
(footage asal 4K dari Google Drive, 5 Dis 2026).
"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor

RAW, OUT = sys.argv[1], sys.argv[2]
SEG = os.path.join(OUT, "seg")
os.makedirs(SEG, exist_ok=True)

SRC = {1: "raw1_164118.mp4", 2: "raw2_164333.mp4", 3: "raw3_164557.mp4", 4: "raw4_164624.mp4"}

# (sumber, mula, durasi, nota)
CUTS = [
    # --- unboxing ---
    (1, 0.3, 1.4, "hook: kotak Sospiro depan kamera"),
    (1, 5.0, 1.6, "koyak plastik"),
    (1, 21.0, 1.6, "tarik plastik"),
    (1, 24.0, 1.8, "angkat kotak, plastik jatuh"),
    (1, 81.0, 1.6, "kotak dalam, corak SOSPIRO"),
    (1, 86.0, 2.2, "angkat penutup, bottle keluar"),
    (1, 93.0, 1.5, "bottle dalam tangan"),
    (1, 104.6, 2.0, "hero bottle close"),
    (1, 112.5, 1.8, "bottle atas kotak"),
    # --- decant ---
    (2, 6.0, 1.5, "syringe masuk bottle"),
    (2, 9.0, 1.5, "sedut perfume"),
    (2, 20.0, 1.8, "syringe ke vial"),
    (2, 23.0, 1.8, "tekan, perfume masuk vial"),
    (2, 39.0, 1.4, "pasang cap vial"),
    (2, 44.0, 1.6, "vial siap"),
    (3, 3.0, 1.8, "label ZZ Scent pada vial"),
    (3, 10.0, 1.4, "vial berdiri depan logo"),
    # --- packing (elak 58-60s: label AWB pelanggan) ---
    (4, 1.5, 1.4, "vial masuk sarung"),
    (4, 15.0, 1.5, "masuk bubble mailer"),
    (4, 23.0, 1.4, "masuk kotak"),
    (4, 31.5, 1.5, "kotak tutup"),
    (4, 42.0, 1.4, "masuk polymailer"),
    (4, 47.0, 1.5, "seal"),
    (4, 61.0, 1.7, "penutup: bottle + kotak + logo"),
]

GRADE = (
    "scale=1080:1920:flags=lanczos,fps=30,"
    "eq=contrast=1.08:saturation=1.12:gamma=0.97,"
    "colorbalance=rm=0.03:bm=-0.03:rh=0.02:bh=-0.02,"
    "unsharp=5:5:0.6:5:5:0.0"
)


def cut(i_c):
    i, (src, ss, dur, _) = i_c
    out = os.path.join(SEG, f"{i:02d}.mov")
    fade = f"afade=t=in:d=0.02,afade=t=out:st={dur-0.03:.3f}:d=0.03"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-ss", f"{ss}", "-t", f"{dur}",
        "-i", os.path.join(RAW, SRC[src]),
        "-vf", GRADE, "-af", f"aresample=48000,{fade}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
        "-c:a", "pcm_s16le", "-ac", "2", out,
    ], check=True)
    return out


with ThreadPoolExecutor(4) as ex:
    segs = list(ex.map(cut, enumerate(CUTS)))

lst = os.path.join(OUT, "list.txt")
with open(lst, "w") as f:
    f.writelines(f"file '{s}'\n" for s in segs)

# Audio: buang bass/dengung, kurangkan noise latar, naikkan bunyi ASMR, loudness ~-15 LUFS
AUDIO = (
    "highpass=f=180,lowpass=f=16000,afftdn=nr=14:nf=-35,"
    "acompressor=threshold=-28dB:ratio=3:attack=5:release=80,"
    "loudnorm=I=-15:TP=-1.5:LRA=9"
)
final = os.path.join(OUT, "zzscent-sospiro-unbox-decant-pack.mp4")
subprocess.run([
    "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
    "-af", AUDIO, "-c:v", "libx264", "-preset", "slow", "-crf", "18",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", final,
], check=True)
print(final)
