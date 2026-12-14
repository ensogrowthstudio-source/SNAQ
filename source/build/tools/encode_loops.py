#!/usr/bin/env python3
"""A4: re-encodeaza loop-urile A1 -> build/media/<slug>.mp4 (H.264, 720 px, fara audio, faststart, ping-pong fara salt)
si scrie build/media/loops.json cu parametrii de aliniere cu hero_cut (CSS: translate/scale la start + contra-zoom ca burgerul sa ramana pe loc).
 - fundalul video e corectat (lutrgb) la #0D0B09 masurand colturile cadrului 0
 - zoom-out z + pad cu #0D0B09 ca burgerul sa nu iasa din cadru la finalul push-in-ului
 - rola: doar primele ~1,2 s din sursa (iese din cadru dupa), incetinit 1,8x
usage: encode_loops.py [crf]"""
import json, subprocess, sys, tempfile, glob, os
from pathlib import Path
import numpy as np
from PIL import Image

B = Path(__file__).resolve().parent.parent; ROOT = B.parent
CRF = sys.argv[1] if len(sys.argv) > 1 else "24"
BG = (13, 11, 9)
CFG = {  # frames din sursa pastrate (24 fps), zoom-out, incetinire
    "double-bacon": dict(n=60, z=0.95, slow=1.0),
    "double-el-chapo": dict(n=84, z=0.95, slow=1.0),
    "italian-beef-roll": dict(n=28, z=0.93, slow=1.8),
}
meta = json.loads((B / "img/meta.json").read_text())
tmp = Path(tempfile.mkdtemp())

def frame(src, idx, scale=None):
    out = tmp / "f.png"
    vf = f"select=eq(n\\,{idx})" + (f",{scale}" if scale else "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", vf, "-vframes", "1", str(out)], check=True)
    return np.array(Image.open(out).convert("RGB")).astype(int)

def bbox(a):  # fractii din cadrul 720x960
    m = a.max(axis=2) > 70
    cols, rows = m.sum(0), m.sum(1)
    xs, ys = np.where(cols > 6)[0], np.where(rows > 6)[0]
    return xs.min(), xs.max() + 1, ys.min(), ys.max() + 1

res = {}
for slug, c in CFG.items():
    src = ROOT / f"assets/gen/{slug}/loop.mp4"
    f0 = frame(src, 0, "scale=720:-2")
    corners = np.concatenate([f0[:24, :24].reshape(-1, 3), f0[:24, -24:].reshape(-1, 3), f0[-24:, :24].reshape(-1, 3), f0[-24:, -24:].reshape(-1, 3)])
    cm = corners.mean(0); off = [round(BG[i] - cm[i]) for i in range(3)]
    w = int(720 * c["z"]) // 2 * 2
    n = c["n"]
    lut = ":".join(f"{ch}='clip(val{o:+d},0,255)'" for ch, o in zip("rgb", off))
    sl = f",setpts={c['slow']}*PTS,minterpolate=fps=24:mi_mode=blend" if c["slow"] != 1.0 else ""
    vf = (f"[0:v]trim=end_frame={n},setpts=PTS-STARTPTS,scale={w}:-2:flags=lanczos,lutrgb={lut},"
          f"pad=720:960:(ow-iw)/2:(oh-ih)/2:color=0x{BG[0]:02X}{BG[1]:02X}{BG[2]:02X}{sl},fps=24,split=2[a][b];"
          f"[b]trim=start_frame=1:end_frame={{M}},reverse,setpts=PTS-STARTPTS[r];[a][r]concat=n=2:v=1[o]")
    # numarul real de cadre al segmentului inainte (cu incetinire) = ceil(n*slow)
    nf = round(n * c["slow"])
    out = B / "media" / f"{slug}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-an", "-filter_complex", vf.replace("{M}", str(nf - 1)), "-map", "[o]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF, "-profile:v", "high", "-pix_fmt", "yuv420p", "-g", "48", "-r", "24",
                    "-movflags", "+faststart", str(out)], check=True)
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames,duration", "-of", "json", str(out)], capture_output=True, text=True).stdout)["streams"][0]
    a0, a1 = frame(out, 0), frame(out, nf - 1)
    b0, b1 = bbox(a0), bbox(a1)
    # cadrul video (3:4) afisat cover in cutia 4:5 (latime = cutie): y_cutie = (y/960*4/3 - 1/24)/1.25
    def tob(b): return [b[0] / 720, (b[2] / 960 * 4 / 3 - 1 / 24) / 1.25, b[1] / 720, (b[3] / 960 * 4 / 3 - 1 / 24) / 1.25]
    v0, v1, H = tob(b0), tob(b1), meta["hero"][slug]["bbox"]
    s0 = (H[2] - H[0]) / (v0[2] - v0[0])
    cxv, cyv = (v0[0] + v0[2]) / 2, (v0[1] + v0[3]) / 2; cxh, cyh = (H[0] + H[2]) / 2, (H[1] + H[3]) / 2
    tx, ty = cxh - (0.5 + s0 * (cxv - 0.5)), cyh - (0.5 + s0 * (cyv - 0.5))
    k = (v0[2] - v0[0]) / (v1[2] - v1[0])      # contra-zoom la varful push-in-ului
    res[slug] = {"bytes": out.stat().st_size, "dur": float(pr["duration"]), "frames": int(pr["nb_frames"]), "bg_off": off, "bg_corner": [round(x, 1) for x in cm],
                 "bbox0": [round(x, 3) for x in v0], "bbox_end": [round(x, 3) for x in v1], "hero_bbox": [round(x, 3) for x in H],
                 "css": {"--vtx": f"{tx*100:.2f}%", "--vty": f"{ty*100:.2f}%", "--vs": f"{s0:.4f}", "--vk": f"{k:.4f}", "--vdur": f"{float(pr['duration']):.3f}s"}}
    print(slug, res[slug]["bytes"] // 1024, "KB", res[slug]["dur"], "s", res[slug]["css"], "bg_off", off)
(B / "media/loops.json").write_text(json.dumps(res, indent=1))
