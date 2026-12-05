import sys, numpy as np, onnxruntime as ort
from PIL import Image
m=ort.InferenceSession(sys.argv[1]); inp=m.get_inputs()[0]
print(inp.shape)
for f in sys.argv[2:]:
    im=Image.open(f).convert('RGBA'); a=im.getchannel('A')
    rgb=np.asarray(im.convert('RGB'),np.float32)/255
    x=rgb.transpose(2,0,1)[None]
    y=m.run(None,{inp.name:x})[0][0].transpose(1,2,0)
    y=np.clip(y*255,0,255).astype(np.uint8)
    out=Image.fromarray(y); W,H=out.size
    lz=im.convert('RGB').resize((W,H),Image.LANCZOS)
    out=Image.blend(lz,out,0.8).convert('RGBA')
    out.putalpha(a.resize((W,H),Image.LANCZOS))
    out.save(f.replace('.png','_sr.png')); print(f,out.size)
