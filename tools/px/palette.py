"""Ground Zero master palette: 48 colors, cyberpunk night."""
import numpy as np
from PIL import Image
P=[
 # night shadows (purple-navy)
 (14,9,22),(26,17,40),(40,27,62),(58,40,88),
 # cool teal
 (20,42,56),(28,70,84),(40,106,114),(70,150,148),
 # cyan neon
 (64,200,228),(150,238,255),(224,252,255),
 # pink / magenta neon
 (112,28,86),(182,40,118),(250,84,160),(255,176,214),
 # warm sodium / fire
 (86,38,24),(148,70,32),(208,112,42),(248,172,72),(255,222,146),
 # reds
 (72,20,30),(132,30,42),(200,52,54),
 # skin
 (110,60,58),(162,98,80),(208,142,106),(240,188,146),(255,226,194),
 # olive / green
 (44,46,32),(74,80,46),(114,116,66),(154,152,92),
 # grays (cool)
 (38,38,50),(62,62,78),(94,94,112),(132,134,150),(178,180,194),(222,224,232),(248,248,252),
 # browns
 (54,34,32),(88,58,46),(128,88,62),
 # blues
 (36,50,98),(62,84,148),(104,134,204),
 # purples
 (82,44,112),(124,72,164),(176,116,216),
]
assert len(P)==48,len(P)
PA=np.array(P,float)
def _lab(rgb):
    c=rgb/255.0; c=np.where(c>0.04045,((c+0.055)/1.055)**2.4,c/12.92)
    M=np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]])
    xyz=c@M.T/np.array([0.95047,1.0,1.08883])
    f=np.where(xyz>0.008856,np.cbrt(xyz),7.787*xyz+16/116)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
PL=_lab(PA)
def remap(img):
    im=img.convert('RGBA'); a=np.array(im); rgb=a[...,:3].astype(float)
    L=_lab(rgb.reshape(-1,3)); d=((L[:,None,:]-PL[None,:,:])**2).sum(-1); idx=d.argmin(1)
    out=a.copy(); out[...,:3]=PA[idx].reshape(rgb.shape).astype(np.uint8)
    return Image.fromarray(out,'RGBA')
def swatch(path):
    s=Image.new('RGB',(12*24,4*24))
    for i,c in enumerate(P): s.paste(c,((i%12)*24,(i//12)*24,(i%12)*24+24,(i//12)*24+24))
    s.save(path)
