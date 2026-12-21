import onnxruntime as ort, numpy as np
from PIL import Image
S=ort.InferenceSession('/tmp/claude-0/s/409152755040/scratchpad/models/u2net_human_seg.onnx'); NM=S.get_inputs()[0].name
def hseg(rgb):
    im=Image.fromarray(rgb); x=np.asarray(im.resize((320,320)),np.float32)/255
    x=(x-[0.485,0.456,0.406])/[0.229,0.224,0.225]
    o=S.run(None,{NM:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]
    o=(o-o.min())/(o.max()-o.min()+1e-6)
    return np.asarray(Image.fromarray((o*255).astype(np.uint8)).resize(im.size,Image.BILINEAR),np.float32)/255
