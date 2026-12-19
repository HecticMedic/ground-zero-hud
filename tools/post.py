import sys,glob,os
from PIL import Image, ImageFilter
SRC='/home/claude/gz-assets/spr/raw'; DST='/home/claude/gz-assets/spr'
def proc(f):
    im=Image.open(f).convert('RGBA'); w,h=im.size
    sm=im.resize((w//2,h//2),Image.BOX)
    a=sm.getchannel('A').point(lambda v:255 if v>110 else 0)
    rgb=sm.convert('RGB').quantize(40,method=Image.MEDIANCUT).convert('RGB')
    out=Image.new('RGBA',sm.size,(0,0,0,0)); out.paste(rgb,(0,0),a)
    dil=a.filter(ImageFilter.MaxFilter(3))
    edge=Image.new('RGBA',sm.size,(14,10,18,255)); ol=Image.new('RGBA',sm.size,(0,0,0,0)); ol.paste(edge,(0,0),dil)
    ol.alpha_composite(out)
    ol.save(os.path.join(DST,os.path.basename(f)))
for f in sorted(glob.glob(SRC+'/'+(sys.argv[1] if len(sys.argv)>1 else '*')+'.png')): proc(f)
