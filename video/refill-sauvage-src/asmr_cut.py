"""ASMR version: natural grade (hable tonemap), ASMR parts at 1x with original audio,
other parts sped up and silent. Writes seg_asmr/NN.mp4 (video+audio) and segments.json."""
import json, os, subprocess, sys, zlib
from concurrent.futures import ThreadPoolExecutor

E = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(E), "img4956", "IMG_4956.MOV")
OUT = os.path.join(E, "seg_asmr")
os.makedirs(OUT, exist_ok=True)

# (start, end, speed, asmr_audio, label[, extra_audio_filter])
SEGS = [
    # opener: spray mist shot (same moment is also used near the end)
    (192.05, 194.0, 1.0, True, "spray_hook"),
    (0.0, 2.3, 1.0, True, "hook"),
    (4.0, 8.5, 2.0, False, "box"),
    (14.8, 21.0, 1.0, True, "asmr_wrap"),
    (21.0, 33.3, 4.0, False, "unbox_fast"),
    (33.3, 37.2, 1.0, True, "asmr_pouch"),
    (38.5, 44.5, 2.0, False, "refill_bottle"),
    (94.0, 99.0, 1.0, True, "asmr_attach"),
    (99.0, 104.0, 2.5, False, "attach_fast"),
    (104.0, 110.0, 1.0, True, "asmr_flow"),
    (125.0, 148.5, 9.0, False, "fill_timelapse"),
    # mic held behind the bottle: liquid sound rises then stops when full (~157.8s)
    (148.5, 159.0, 1.0, True, "asmr_mic_fill", "highpass=f=250,lowpass=f=7000,afftdn=nr=12:nf=-72,volume=12dB"),
    (160.8, 163.8, 1.0, True, "asmr_detach"),
    (163.8, 177.0, 4.0, False, "detach_fast"),
    (177.0, 182.5, 1.0, True, "asmr_sprayer"),
    (182.5, 191.8, 3.0, False, "sprayer_fast"),
    (191.8, 196.0, 1.0, True, "asmr_spray"),
    (196.5, 203.5, 1.0, True, "end"),
]

VF = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
      "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1080:1920:flags=lanczos,"
      "setpts=(PTS-STARTPTS)/{sp},fps=30")


def render(i_seg):
    i, seg = i_seg
    s, e, sp, asmr, label = seg[:5]
    extra = (seg[5] + ",") if len(seg) > 5 else ""
    d = e - s
    out_d = d / sp
    key = f"{label}_{s}_{e}_{sp}_{int(asmr)}_{zlib.crc32(extra.encode()) if extra else 0}"
    path = os.path.join(OUT, key + ".mp4")
    if os.path.exists(path.replace(".mp4", ".mov")):
        return i, label, out_d, key
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{s}", "-t", f"{d}", "-i", SRC]
    if asmr:
        af = (f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asetpts=PTS-STARTPTS,{extra}"
              f"afade=t=in:d=0.06,afade=t=out:st={out_d-0.1:.3f}:d=0.1[a]")
    else:
        cmd += ["-f", "lavfi", "-t", f"{out_d:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        af = "[1:a]anull[a]"
    fc = f"[0:v]{VF.format(sp=sp)}[v];{af}"
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{out_d:.3f}",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-c:a", "pcm_s16le", path.replace(".mp4", ".mov")]
    subprocess.run(cmd, check=True)
    return i, label, out_d, key


with ThreadPoolExecutor(max_workers=3) as ex:
    res = sorted(ex.map(render, enumerate(SEGS, 1)))
meta = []
for (i, label, od, key), seg in zip(res, SEGS):
    real = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", os.path.join(OUT, key + ".mov")]).strip())
    meta.append({"n": i, "file": key + ".mov", "label": label, "src": [seg[0], seg[1]], "speed": seg[2], "asmr": seg[3], "dur": real})
    print(f"{i:02d} {label:16s} {seg[0]:6.1f}-{seg[1]:6.1f} x{seg[2]:<4} {'ASMR' if seg[3] else '    '} {real:.2f}s")
json.dump(meta, open(os.path.join(E, "segments_asmr.json"), "w"), indent=1)
print("total", round(sum(m["dur"] for m in meta), 2))
