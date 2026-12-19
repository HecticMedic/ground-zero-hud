import sys,os; sys.path.insert(0,'/tmp/hand')
from portrait import *
CL={'jacket':[(116,114,136),(86,84,104),(62,60,80),(44,42,58),(28,26,40)],'tan':[(204,180,128),(166,140,94),(126,104,68),(90,72,50),(60,48,36)],
 'leather':[(160,108,82),(122,78,58),(90,54,42),(62,36,32),(40,24,24)],'navy':[(96,120,180),(66,86,142),(44,58,104),(28,36,72),(18,22,46)],
 'cardigan':[(196,170,134),(160,132,100),(122,98,74),(86,68,52)],'tidewell':[(160,170,180),(122,132,144),(90,98,110),(62,68,80)]}
HAIR={'purple':[(150,96,180),(110,66,140),(78,46,104),(52,30,72)],'brown':[(150,104,70),(112,74,48),(80,52,36),(54,34,28)],
 'black':[(74,68,86),(48,42,58),(32,28,42),(20,16,28)],'red':[(250,96,60),(214,60,40),(160,40,32),(108,28,26)],
 'gray':[(206,206,212),(166,166,176),(126,126,138),(88,88,100)],'white':[(246,246,250),(214,214,224),(170,170,186),(120,120,140)]}
PORTS={
 'keys':dict(bg=(60,40,80),skin='pale',hair=HAIR['purple'],cloth=CL['jacket'],style='bob',hw=10,jaw=6.5,neck=4,shw=20,mouth=2,lip=(170,110,120),over=[goggles],cloth_det=[collar_jacket(0)]),
 'rina':dict(bg=(56,60,44),skin='light',hair=HAIR['brown'],cloth=CL['jacket'],style='ponytail',hw=9.5,jaw=6,neck=3.6,shw=19,mouth=2,eye=(96,120,70),cloth_det=[vest([(150,150,108),(118,118,80),(86,86,58),(60,58,44)])],smirk=True),
 'mateo':dict(bg=(66,56,40),skin='tan',hair=HAIR['black'],cloth=CL['tan'],style='buzz',hw=11,jaw=8.5,neck=5,shw=24,heavybrow=True,face_det=[beard()],cloth_det=[tacvest]),
 'rooster':dict(bg=(70,40,36),skin='light',hair=HAIR['red'],cloth=CL['leather'],style='mohawk',hw=11.5,jaw=9,neck=5.5,shw=26,mouth=3,smirk=True,eye=(80,110,140),face_det=[stubble],cloth_det=[leather]),
 'nico':dict(bg=(36,46,74),skin='brown',hair=HAIR['black'],cloth=CL['navy'],style='short',hw=10,jaw=6.8,neck=4,shw=20,mouth=2,cloth_det=[collar_jacket(0),stetho,strap((170,40,40))]),
 'dell':dict(bg=(70,50,40),skin='light',hair=HAIR['gray'],cloth=CL['leather'],style='bald',sides=True,hw=11,jaw=8.5,neck=5.5,shw=23,heavybrow=True,face_det=[wrinkles,beard()],beardc=HAIR['gray'],cloth_det=[leather]),
 'abbess':dict(bg=(40,60,80),skin='brown',hair=HAIR['white'],cloth=CL['cardigan'],style='whitebob',hw=10,jaw=7,neck=4,shw=21,mouth=2,face_det=[wrinkles],cloth_det=[cardigan,rosary]),
 'sayer':dict(bg=(50,58,66),skin='light',hair=HAIR['brown'],cloth=CL['tidewell'],style='short',hw=12,jaw=10,neck=6,shw=27,heavybrow=True,eye=(90,110,130),face_det=[stubble,scar],cloth_det=[tidewell,sigma_seams]),
}
os.makedirs('/tmp/hand/por',exist_ok=True)
for n,c in PORTS.items(): portrait(c).save(f'/tmp/hand/por/{n}.png')
from PIL import Image
o=Image.new('RGBA',(64*4+12,64*2+4),(20,20,26,255))
for i,n in enumerate(PORTS): o.alpha_composite(Image.open(f'/tmp/hand/por/{n}.png'),((i%4)*68,(i//4)*68))
o.resize((o.width*4,o.height*4),Image.NEAREST).save('/tmp/hand/por_all.png'); print('ok')
