#!/usr/bin/env python3
"""ZZ Scent - edit gaya 'Alcohol Or Cigarette??' guna footage sendiri.

Struktur, transisi, slow-mo dan mood lighting ikut video rujukan
(video/rujukan-alcohol-cigarette/BREAKDOWN.md). Footage semua dari ZZ Scent.

Usage: build.py RAW_DIR OUT_DIR
RAW_DIR mesti ada (dari Google Drive, 13 Dis 2026):
  20260814_183443.mp4        Creed Green Irish Tweed (4K 60fps)
  2026-08-22-193758476.mp4   Creed Silver Mountain Water (1080p 30fps)
  20261205_165429.mp4        rak gelap, lampu spot (4K 60fps)
Output:
  zzscent-alcohol-or-cigarette.mp4         opening asli dari video rujukan
  zzscent-alcohol-or-cigarette-bersih.mp4  opening dibuat semula, tiada watermark orang lain
"""
import os, subprocess, sys

RAW, OUT = sys.argv[1], sys.argv[2]
SEG = os.path.join(OUT, "seg")
os.makedirs(SEG, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.dirname(HERE)
FONTS = os.path.join(VID, "fonts")
SERIF = os.path.join(FONTS, "BodoniModa-600.ttf")
SERIF_B = os.path.join(FONTS, "BodoniModa-700.ttf")
INTER = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
REF_OPEN = os.path.join(VID, "rujukan-alcohol-cigarette", "opening-alcohol-or-cigarette.mp4")
HANDLE = "@zz.scentempire"

FPS = 30
W, H = 1080, 1920
BEAT = 60 / 102
KICK = [1.5 + 2 * BEAT * i for i in range(12)]  # hentakan muzik

# --- timeline (saat output), transisi jatuh atas hentakan ---
T_OPEN = 1.5
WIPE = (KICK[1], 0.554)            # A -> B : wipe garis putih kiri -> kanan
XF_BC = (KICK[3] - 0.2, 0.4)       # B -> C : dissolve
XF_CE = (KICK[6] - 0.25, 0.5)      # C -> E : dissolve
XF_ED = (KICK[8] - 0.25, 0.5)      # E -> D : dissolve
CUT = KICK[11]                     # blur-out habis, muzik potong mati
BLUR = 0.59
BOOM = CUT + 0.76                  # 'boom' + logo end card
TOTAL = 19.0

ends = {"A": WIPE[0] + WIPE[1], "B": XF_BC[0] + XF_BC[1], "C": XF_CE[0] + XF_CE[1],
        "E": XF_ED[0] + XF_ED[1], "D": CUT}
starts = {"A": T_OPEN, "B": WIPE[0], "C": XF_BC[0], "E": XF_CE[0], "D": XF_ED[0]}
dur = {k: ends[k] - starts[k] for k in ends}

FIT = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
# grade: makin lama makin gelap (rujukan: luma 59 -> 66 -> 39 -> 25), warm, vignette
WARM = "colorbalance=rs=0.06:bs=-0.07:rm=0.05:bm=-0.05:rh=0.03:bh=-0.04"
GRADE = {
    "A": f"eq=contrast=1.1:brightness=-0.05:saturation=0.85:gamma=0.85,{WARM},vignette=angle=PI/4.5",
    "B": f"eq=contrast=1.22:brightness=-0.06:saturation=0.75:gamma=0.78,{WARM},vignette=angle=PI/3.2",
    "C": f"eq=contrast=1.25:brightness=-0.08:saturation=0.7:gamma=0.72,{WARM},vignette=angle=PI/3",
    "E": f"eq=contrast=1.2:brightness=-0.07:saturation=0.7:gamma=0.75,{WARM},vignette=angle=PI/3",
    "D": f"eq=contrast=1.25:brightness=-0.06:saturation=0.55:gamma=0.7,{WARM},vignette=angle=PI/3",
}
INTERP = "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"

# crop tambahan sebelum FIT (rak Tom Ford jauh dalam frame 4K, jadi crop 1.4x ke baris botol)
PRE = {"E": "crop=iw/1.4:ih/1.4:(iw-ow)/2:ih*0.40-oh/2"}

# (fail, mula, akhir, laju, reverse?, interpolate?)  laju 0.5 = slow-mo
SHOTS = {
    "A": ("20260814_183443.mp4", 3.2, 5.8, 1.5, True, False),     # tangan ambil botol dari rak
    "B": ("20260814_183443.mp4", 0.2, None, 0.5, False, False),   # Creed GIT dalam tangan
    "C": ("2026-08-22-193758476.mp4", 6.9, None, 0.5, False, True),  # Creed SMW
    "E": ("20261205_165429.mp4", 0.3, None, 0.5, False, False),   # rak Tom Ford (Vanille Fatale)
    "D": ("20261205_165429.mp4", 14.0, None, 0.5, False, False),  # rak gelap, lampu spot
}

ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-an"]


def run(cmd):
    print(" ".join(cmd[:6]), "...", flush=True)
    subprocess.run(cmd, check=True)


def render_shot(k):
    f, ss, to, speed, rev, interp = SHOTS[k]
    d = dur[k]
    src_len = to - ss if to else d * speed
    vf = [f"trim=start={ss}:duration={src_len:.4f}", "setpts=PTS-STARTPTS"]
    if k in PRE:
        vf.append(PRE[k])
    vf.append(FIT)
    if rev:
        vf.append("reverse")
    if interp:
        vf.append(INTERP)
    vf += [f"setpts=PTS/{speed}", f"fps={FPS}", GRADE[k], f"trim=duration={d:.4f}", "setpts=PTS-STARTPTS"]
    if k == "D":  # blur-out + gelap ke hitam di hujung
        b0 = d - BLUR
        chain = ",".join(vf)
        fc = (f"[0:v]{chain},split[s][c];[c]gblur=sigma=45[bl];"
              f"[s][bl]xfade=transition=fade:duration={BLUR}:offset={b0:.4f},"
              f"fade=out:st={b0:.4f}:d={BLUR},trim=duration={d:.4f}[v]")
        run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(RAW, f), "-filter_complex", fc,
             "-map", "[v]", *ENC, os.path.join(SEG, f"{k}.mp4")])
        return
    run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(RAW, f), "-vf", ",".join(vf),
         *ENC, os.path.join(SEG, f"{k}.mp4")])


def esc(s):
    return s.replace(":", r"\:").replace("'", r"\'")


def render_title():
    """Title card dibuat semula: hitam, 3 baris serif, fade out 1.0 -> 1.5 s."""
    a = "alpha='if(lt(t,1.0),1,max(0,1-(t-1.0)/0.5))'"
    lines = [("Alcohol", 815), ("Or", 935), ("Cigarette??", 1055)]
    dt = ",".join(f"drawtext=fontfile={SERIF}:text='{esc(s)}':fontsize=84:fontcolor=white:"
                  f"x=(w-tw)/2:y={y}:{a}" for s, y in lines)
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
         f"color=black:s={W}x{H}:r={FPS}:d={T_OPEN}", "-vf", dt + ",format=yuv420p",
         *ENC, os.path.join(SEG, "T_bersih.mp4")])


def render_ref_title():
    run(["ffmpeg", "-v", "error", "-y", "-i", REF_OPEN, "-vf", f"{FIT},fps={FPS},format=yuv420p",
         *ENC, os.path.join(SEG, "T_asal.mp4")])


def render_end():
    d = TOTAL - CUT
    s = BOOM - CUT
    a1 = f"alpha='if(lt(t,{s}),0,if(lt(t,{s}+0.35),(t-{s})/0.35,if(gt(t,{d}-0.6),max(0,({d}-t)/0.6),1)))'"
    s2 = s + 0.35
    a2 = f"alpha='if(lt(t,{s2}),0,if(lt(t,{s2}+0.4),(t-{s2})/0.4,if(gt(t,{d}-0.6),max(0,({d}-t)/0.6),1)))'"
    vf = (f"drawtext=fontfile={SERIF_B}:text='ZZ SCENT':fontsize=120:fontcolor=white:x=(w-tw)/2:y=850:{a1},"
          f"drawtext=fontfile={INTER}:text='{HANDLE}':fontsize=44:fontcolor=white@0.9:x=(w-tw)/2:y=1010:{a2},"
          "format=yuv420p")
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}:d={d:.4f}",
         "-vf", vf, *ENC, os.path.join(SEG, "END.mp4")])


def assemble(title, name, ref_audio):
    ins = [title] + [os.path.join(SEG, f"{k}.mp4") for k in "ABCED"] + [os.path.join(SEG, "END.mp4")]
    args = []
    for p in ins:
        args += ["-i", p]
    args += ["-i", os.path.join(OUT, "music.wav"), "-i", REF_OPEN]
    wo, wd = WIPE
    wm_split = XF_ED[0] + XF_ED[1] / 2
    fc = [
        "[0:v][1:v]concat=n=2:v=1:a=0,settb=1/30000[ta]",
        "[2:v]settb=1/30000[b]",
        f"[ta][b]xfade=transition=wiperight:duration={wd}:offset={wo:.4f}[x1]",
        f"color=white:s=10x{H}:r={FPS}[line]",
        f"[x1][line]overlay=x='(t-{wo:.4f})/{wd}*W-5':y=0:enable='between(t,{wo:.4f},{wo + wd:.4f})':shortest=1[x1l]",
        "[3:v]settb=1/30000[c]",
        f"[x1l][c]xfade=transition=fade:duration={XF_BC[1]}:offset={XF_BC[0]:.4f}[x2]",
        "[4:v]settb=1/30000[e]",
        f"[x2][e]xfade=transition=fade:duration={XF_CE[1]}:offset={XF_CE[0]:.4f}[x3]",
        "[5:v]settb=1/30000[d]",
        f"[x3][d]xfade=transition=fade:duration={XF_ED[1]}:offset={XF_ED[0]:.4f}[x4]",
        "[6:v]settb=1/30000[end]",
        "[x4][end]concat=n=2:v=1:a=0[cat]",
        # handle ZZ Scent: atas kanan, pindah ke kiri bawah untuk shot gelap (macam rujukan)
        f"[cat]drawtext=fontfile={INTER}:text='{HANDLE}':fontsize=32:fontcolor=white@0.85:"
        f"x=w-tw-70:y=290:enable='between(t,{T_OPEN},{wm_split:.3f})',"
        f"drawtext=fontfile={INTER}:text='{HANDLE}':fontsize=32:fontcolor=white@0.85:"
        f"x=110:y=1300:enable='between(t,{wm_split:.3f},{CUT - BLUR:.3f})',format=yuv420p[v]",
    ]
    if ref_audio:
        fc += [
            f"[8:a]atrim=0:{T_OPEN},afade=t=out:st={T_OPEN - 0.06}:d=0.06,asetpts=PTS-STARTPTS[ra]",
            f"[7:a]atrim=start={T_OPEN},asetpts=PTS-STARTPTS[ma]",
            "[ra][ma]concat=n=2:v=0:a=1[a]",
        ]
    else:
        fc += ["[7:a]anull[a]"]
    run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fc),
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
         "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", "-t", str(TOTAL), os.path.join(OUT, name)])


if __name__ == "__main__":
    for k in "ABCED":
        print(k, f"{starts[k]:.3f} -> {ends[k]:.3f} ({dur[k]:.3f}s)")
    run([sys.executable, os.path.join(HERE, "music.py"), os.path.join(OUT, "music.wav"),
         str(TOTAL), f"{CUT:.4f}", f"{BOOM:.4f}", str(T_OPEN)])
    for k in "ABCED":
        render_shot(k)
    render_title()
    render_ref_title()
    render_end()
    assemble(os.path.join(SEG, "T_asal.mp4"), "zzscent-alcohol-or-cigarette.mp4", True)
    assemble(os.path.join(SEG, "T_bersih.mp4"), "zzscent-alcohol-or-cigarette-bersih.mp4", False)
