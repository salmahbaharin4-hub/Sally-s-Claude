"""Sediakan footage: buang watermark TikTok (inpaint huruf sahaja), flip selfie,
AI upscale + grade (guna enhance.py). Output 928x1696 tanpa audio.

Guna:
  python3 prep.py <model.onnx> selfie <v1.mp4> <out.mp4> <mula> <tempoh> <mask_dir>
  python3 prep.py <model.onnx> rear   <v.mp4> <out.mp4> <mula> <tempoh> <mask_dir>   (kamera belakang, tanpa flip)
  python3 prep.py <model.onnx> booth  <v2_stab.mp4> <out.mp4> <mula> <tempoh>
"""
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "produk-terapung-live"))
import enhance  # noqa: E402

model, kind, src, out, ss, dur = sys.argv[1:7]
mask_dir = sys.argv[7] if len(sys.argv) > 7 else None
enhance.load(model)
w0, h0 = 464, 848
SWITCH = int(os.environ.get("SWITCH", 101))  # bingkai: watermark kiri-atas -> kanan-bawah

if kind in ("selfie", "rear"):
    MA = cv2.imread(f"{mask_dir}/ma.png", 0)  # sudah diluaskan (dilate) semasa dibuat
    MB = cv2.imread(f"{mask_dir}/mb.png", 0)

first = int(round(float(ss) * 30))
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps=30,trim=start_frame={first},setpts=PTS-STARTPTS",
                        "-frames:v", str(int(round(float(dur) * 30))), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "928x1696",
                        "-r", "30", "-i", "-", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "10",
                        "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
n = 0
prev_in = prev_out = None  # VFR -> fps=30 ada bingkai berulang: guna semula hasil
while True:
    buf = dec.stdout.read(w0 * h0 * 3)
    if len(buf) < w0 * h0 * 3:
        break
    if prev_in is None or buf != prev_in:
        rgb = np.frombuffer(buf, np.uint8).reshape(h0, w0, 3).copy()
        if kind in ("selfie", "rear"):
            base = MA if first + n < SWITCH else MB  # topeng huruf+logo watermark
            rgb = cv2.inpaint(rgb, base, 5, cv2.INPAINT_TELEA)
        if kind == "selfie":
            rgb = np.ascontiguousarray(rgb[:, ::-1])  # selfie kamera depan: terbalik
        prev_out = enhance.grade(enhance.sr(rgb)).tobytes()
        prev_in = buf
    enc.stdin.write(prev_out)
    n += 1
    if n % 30 == 0:
        print(kind, "frame", n, flush=True)
enc.stdin.close()
enc.wait()
dec.wait()
print("done", kind, n)
