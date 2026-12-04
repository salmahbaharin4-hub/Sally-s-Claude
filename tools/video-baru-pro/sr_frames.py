import subprocess, numpy as np, cv2, onnxruntime as ort, sys
sys.path.insert(0,'.')
SRC="/root/.claude/uploads/3fe85582-6caa-519f-ac23-aa8f4d71c24e/591d7401-5100558135026336456_1.mp4"
sw,sh=464,848; FPS=30; DUR=19.5
def clean_wm(fr, t):
    boxes = []
    if t < 3.0: boxes.append((0, 380, 75, 475))
    if t > 2.6: boxes.append((380, 615, 464, 760))
    hsv = cv2.cvtColor(fr, cv2.COLOR_RGB2HSV)
    mask = np.zeros(fr.shape[:2], np.uint8)
    for x0, y0, x1, y1 in boxes:
        sub = hsv[y0:y1, x0:x1]
        mask[y0:y1, x0:x1] = ((sub[..., 2] > 130) & (sub[..., 1] < 90)).astype(np.uint8) * 255
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8), 2)
    return cv2.inpaint(fr, mask, 4, cv2.INPAINT_TELEA)
so=ort.SessionOptions(); so.intra_op_num_threads=4
s=ort.InferenceSession("models/realesr-general-x4v3.onnx",so,providers=["CPUExecutionProvider"])
p=subprocess.Popen(["ffmpeg","-v","error","-i",SRC,"-t",str(DUR),"-vf",f"fps={FPS}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
OW,OH=1081,1975
i=0
while True:
    raw=p.stdout.read(sw*sh*3)
    if len(raw)<sw*sh*3: break
    fr=np.frombuffer(raw,np.uint8).reshape(sh,sw,3).copy()
    fr=clean_wm(fr,i/FPS)
    y=s.run(None,{"input":(fr.astype(np.float32)/255).transpose(2,0,1)[None]})[0][0].transpose(1,2,0)
    sr=cv2.resize(np.clip(y,0,1),(OW,OH),interpolation=cv2.INTER_AREA)
    la=cv2.resize(fr,(OW,OH),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
    out=(np.clip(0.7*sr+0.3*la,0,1)*255).astype(np.uint8)
    cv2.imwrite(f"srf/{i:04d}.jpg",out[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,97])
    i+=1
    if i%50==0: print(i,flush=True)
print("done",i)
