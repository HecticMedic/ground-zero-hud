import sys, glob, os, re, json
from PIL import Image, ImageFilter
SRC='/home/claude/gz-assets/spr/raw2'; DST='/home/claude/gz-assets/spr2'; PDST='/home/claude/gz-assets/por'
os.makedirs(DST,exist_ok=True); os.makedirs(PDST,exist_ok=True)
PBG={'dec':(58,26,26),'keys':(58,34,69),'rina':(58,45,34),'mateo':(38,48,31),'rooster':(58,29,26),'nico':(29,42,58),'dell':(58,42,34),'abbess':(34,48,58),'sayer':(46,42,26)}
def frame(f):
    im=Image.open(f).convert('RGBA'); w,h=im.size
    return im.resize((w//2,h//2),Image.BOX)
def finish(strip):
    a=strip.getchannel('A').point(lambda v:255 if v>110 else 0)
    rgb=strip.convert('RGB').quantize(56,method=Image.MEDIANCUT).convert('RGB')
    out=Image.new('RGBA',strip.size,(0,0,0,0)); out.paste(rgb,(0,0),a)
    dil=a.filter(ImageFilter.MaxFilter(5))
    ol=Image.new('RGBA',strip.size,(0,0,0,0)); ol.paste(Image.new('RGBA',strip.size,(14,10,18,255)),(0,0),dil)
    ol.alpha_composite(out); return ol
only=sys.argv[1] if len(sys.argv)>1 else ''
groups={}
for f in glob.glob(SRC+'/*.png'):
    b=os.path.basename(f)[:-4]
    if b.startswith('por_'):
        n=b[4:]
        if only and not n.startswith(only): continue
        im=frame(f); bg=Image.new('RGBA',im.size,PBG.get(n,(40,32,48))+(255,))
        for y in range(0,im.size[1],4): bg.paste((0,0,0,40) if False else bg.getpixel((0,y)),(0,y,im.size[0],y+1))
        bg.alpha_composite(im); bg.convert('RGB').quantize(64,method=Image.MEDIANCUT).convert('RGB').save(f'{PDST}/{n}.png'); continue
    m=re.match(r'(.+)_(\d+)$',b); key,i=m.group(1),int(m.group(2))
    if only and not key.startswith(only): continue
    groups.setdefault(key,[]).append((i,f))
for key,fs in groups.items():
    fs.sort(); frames=[frame(f) for _,f in fs]; S=frames[0].size[0]
    strip=Image.new('RGBA',(S*len(frames),S),(0,0,0,0))
    for i,fr in enumerate(frames): strip.paste(fr,(i*S,0))
    finish(strip).save(f'{DST}/{key}.png')
print(len(groups),'strips')
