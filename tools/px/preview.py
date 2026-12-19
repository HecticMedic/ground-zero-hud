import json,sys
from PIL import Image
D='/mnt/user-data/outputs/v8'; meta=json.load(open(D+'/meta.json'))
names=sys.argv[1].split(','); sc=int(sys.argv[2]) if len(sys.argv)>2 else 3
rows=[]
for n in names:
    b=Image.open(f'{D}/{n}_body.png'); h=Image.open(f'{D}/{n}_head.png'); b.alpha_composite(h)
    idx=[t[1]-1 for t in meta[n]]
    if len(sys.argv)>3: idx=list(range(b.width//96))
    r=Image.new('RGBA',(96*len(idx),86),(40,40,52,255))
    for j,i in enumerate(idx): r.alpha_composite(b.crop((i*96,10,i*96+96,96)),(j*96,0))
    rows.append(r)
W=max(r.width for r in rows); out=Image.new('RGBA',(W,86*len(rows)),(40,40,52,255))
for i,r in enumerate(rows): out.alpha_composite(r,(0,i*86))
out.resize((out.width*sc,out.height*sc),Image.NEAREST).save('/tmp/prev.png'); print(out.size)
