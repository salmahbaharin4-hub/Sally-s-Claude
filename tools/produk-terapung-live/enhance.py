"""Footage jadi clear, crisp, sharp, bright: AI upscale x4 (realesr-general-x4v3 ONNX)
-> turun ke 928x1696 -> grade cerah + kontras lembut + tajam + kulit glow sikit.
Output video tanpa audio (untuk render2.py). Ini proses ~2.5s/bingkai di CPU.

Guna: python3 enhance.py <model.onnx> <video_asal> <output.mp4> [mula_saat]
      python3 enhance.py <model.onnx> --frame <in.png> <out.png>   (ujian satu bingkai)
"""
import subprocess
import sys

import cv2
import numpy as np
import onnxruntime as ort

W, H = 928, 1696
M = INP = None


def load(model):
    global M, INP
    opt = ort.SessionOptions()
    opt.intra_op_num_threads = 4
    M = ort.InferenceSession(model, opt)
    INP = M.get_inputs()[0].name


def sr(rgb):
    x = (rgb.astype(np.float32) / 255).transpose(2, 0, 1)[None]
    y = M.run(None, {INP: x})[0][0].transpose(1, 2, 0)
    y = np.clip(y * 255, 0, 255).astype(np.uint8)
    y = cv2.resize(y, (W, H), interpolation=cv2.INTER_AREA)
    lz = cv2.resize(rgb, (W, H), interpolation=cv2.INTER_LANCZOS4)
    return cv2.addWeighted(y, 0.75, lz, 0.25, 0)


def grade(rgb):
    img = rgb.astype(np.float32) / 255
    # dedah cahaya: angkat midtone & bayang
    img = np.clip(img, 0, 1) ** 0.86
    lab = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_RGB2LAB)
    L, A, B = cv2.split(lab)
    L = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8)).apply(L)
    lab = cv2.merge([L, A, B])
    out = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB).astype(np.float32) / 255
    # kulit: cerah + licin sikit (glow)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    skin = ((h < 22) | (h > 170)) & (s > 35) & (s < 170) & (v > 90)
    skin = cv2.GaussianBlur(skin.astype(np.float32), (0, 0), 6)[..., None]
    smooth = cv2.bilateralFilter((out * 255).astype(np.uint8), 9, 30, 9).astype(np.float32) / 255
    out = out * (1 - 0.45 * skin) + smooth * 0.45 * skin
    out = out + 0.05 * skin * (1 - out)
    # saturasi sikit + putih bersih
    hsv2 = cv2.cvtColor((np.clip(out, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv2[..., 1] *= 1.07
    out = cv2.cvtColor(np.clip(hsv2, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32) / 255
    # bloom lembut
    bl = cv2.GaussianBlur(out, (0, 0), 14)
    out = 1 - (1 - out) * (1 - bl * 0.12)
    # tajam (unsharp)
    blur = cv2.GaussianBlur(out, (0, 0), 1.2)
    out = out + 0.55 * (out - blur)
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def main():
  load(sys.argv[1])
  if sys.argv[2] == "--frame":
      rgb = cv2.cvtColor(cv2.imread(sys.argv[3]), cv2.COLOR_BGR2RGB)
      cv2.imwrite(sys.argv[4], cv2.cvtColor(grade(sr(rgb)), cv2.COLOR_RGB2BGR))
      sys.exit()

  SRC, OUT = sys.argv[2], sys.argv[3]
  START = sys.argv[4] if len(sys.argv) > 4 else "0"
  w0, h0 = 464, 848
  dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", START, "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
  enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", "30", "-i", "-", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "10",
                          "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
  n = 0
  while True:
      buf = dec.stdout.read(w0 * h0 * 3)
      if len(buf) < w0 * h0 * 3:
          break
      rgb = np.frombuffer(buf, np.uint8).reshape(h0, w0, 3)
      enc.stdin.write(grade(sr(rgb)).tobytes())
      n += 1
      if n % 30 == 0:
          print("frame", n, flush=True)
  enc.stdin.close()
  enc.wait()
  dec.wait()
  print("done", n)


if __name__ == "__main__":
    main()
