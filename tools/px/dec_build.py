import sys,json; sys.path.insert(0,'/tmp/px')
from humanoid import *
from palette import remap
PAL['gray']=[(206,206,214),(162,164,176),(118,120,134),(80,82,96)]
dec=Char('dec',46,1.3,top='gray',extras=('tattoos','traps','belt'))
dec.hipU,dec.shU,dec.wU,dec.hdU,dec.waistW=20.5,35.5,22.5,41.5,6.6
order=[('stand',POSES['stand']),('walk',POSES['walk']),('punch',POSES['punch']),('kick',POSES['kick']),('block',POSES['block'])]
frames=[];heads=[];tags=[]
for name,ps in order:
    a=len(frames)
    for p in ps:
        q=dict(p);q['NOHEAD']=True
        im=dec.build(q); hx,hy,hr=dec.last_head
        big=Image.new('RGBA',(96,96),(0,0,0,0)); big.alpha_composite(remap(im),(48-CX,90-FEET))
        frames.append(big); heads.append((hx+48-CX,hy+90-FEET,hr))
    tags.append((name,a+1,len(frames)))
# down: full generated with head (rotated)
d=anims(dec,['down'])['down']
a=len(frames)
for i in range(3):
    frames.append(remap(d.crop((i*96,0,i*96+96,96)))); heads.append(None)
tags.append(('down',a+1,len(frames)))
sheet=Image.new('RGBA',(96*len(frames),96),(0,0,0,0))
for i,f in enumerate(frames): sheet.alpha_composite(f,(i*96,0))
sheet.save('/mnt/user-data/outputs/gz/dec_body_sheet.png')
json.dump({'heads':heads,'tags':tags},open('/tmp/px/dec_meta.json','w'))
prev=sheet.copy()
import json as _j
H=["..OOOOOOO..",".OCCcccDDO.","OCCcccDDDDO","ODDDhhhDDDO","OHhEhEEhGhO","OhBBEEEBBhO","OhEYEEEYGhO","OHEEEdGGFHO",".OEEUKKUFO.",".OUUUVVVVO.","..OUUVVVO..","...OOOOO..."]
LG={'O':'#24162A','C':'#6886CC','c':'#3E5494','D':'#243262','h':'#1E1A28','H':'#2E2838','E':'#F0BC92','G':'#D08E6A','F':'#A26250','B':'#1A1128','Y':'#286A72','d':'#A26250','U':'#D89C78','V':'#B2745E','K':'#6E3C3A'}
px=prev.load()
for i,h in enumerate(heads):
    if not h: continue
    x0=i*96+int(round(h[0]))-5; y0=int(h[1]-7.5)
    for r,row in enumerate(H):
        for c,ch in enumerate(row):
            if ch in LG: px[x0+c,y0+r]=tuple(int(LG[ch][k:k+2],16) for k in (1,3,5))+(255,)
bg=Image.new('RGBA',prev.size,(40,40,52,255)); bg.alpha_composite(prev)
bg.crop((0,30,96*16,96)).resize((96*16*2,132),Image.NEAREST).save('/tmp/decbody.png')
print(len(frames),tags); print([ (round(h[0],1),round(h[1],1),round(h[2],1)) if h else None for h in heads])
