import sys, os; sys.path.insert(0,'/tmp/px')
from humanoid import *
PAL.update({
 'suit':[(110,112,124),(78,80,92),(56,58,68),(38,38,48)],
 'hivis':[(255,190,80),(236,140,40),(180,96,30),(120,60,24)],
 'turnout':[(214,190,110),(176,150,74),(130,108,50),(86,70,36)],
 'helmet':[(240,90,70),(200,50,40),(150,32,30),(100,22,24)],
 'grayhair':[(200,200,206),(160,160,170),(120,120,132),(84,84,96)],
 'whitehair':[(246,246,250),(214,214,224),(170,170,186),(120,120,140)],
 'scrubs':[(140,190,220),(100,154,196),(70,116,160),(46,80,120)],
 'cardigan':[(176,150,120),(140,114,88),(104,82,62),(70,54,44)],
 'redhood':[(220,80,80),(176,50,52),(130,34,40),(86,24,30)],
 'metal':[(200,210,222),(150,160,176),(104,112,130),(70,74,90)],
 'tidewell':[(150,160,170),(112,122,134),(80,88,100),(54,60,70)],
})
PAL.update({
 'gray':[(206,206,214),(162,164,176),(118,120,134),(80,82,96)],
 'green':[(120,170,110),(84,132,78),(58,96,56),(38,64,40)],
 'maroon':[(170,80,90),(128,52,64),(92,36,48),(60,24,34)],
 'mustard':[(226,190,90),(186,148,56),(140,108,40),(96,72,30)],
})
C=Char
CAST={
 'dec':(C('dec',46,1.25,top='gray',extras=('tattoos',)),['stand','walk','punch','kick','block','down']),
 'keys':(C('keys',37,0.68,'skin_pale','jacket',True,'black',hair='khair',style='bob',extras=('goggles','deck')),['stand','walk','aim','shoot','down']),
 'rina':(C('rina',39,0.72,'skin_light','jacket',True,'black',hair='brownhair',style='ponytail',extras=('vest','crutches','stumpL')),['crutch','down']),
 'mateo':(C('mateo',42,0.88,'skin_tan','tanjacket',True,'black',hair='blackhair',style='short',extras=('rifle','beard')),['stand','walk','aim','shoot','down']),
 'rooster':(C('rooster',41,0.85,'skin_light','leather',True,'denim',hair='redhair',style='mohawk'),['stand','walk','aim','shoot','down']),
 'nico':(C('nico',38,0.7,'skin_brown','navy',True,'black',hair='blackhair',style='short',extras=('stetho','bag')),['stand','walk','aim','shoot','down']),
 'dell':(C('dell',40,0.9,'skin_light','leather',True,'black',hair='grayhair',style='bald',extras=('beard',)),['stand','walk','aim','shoot','down']),
 'abbess':(C('abbess',37,0.75,'skin_brown','cardigan',True,'scrubs',hair='whitehair',style='bob'),['stand','walk','punch','down']),
 'sayer':(C('sayer',44,1.0,'skin_light','tidewell',True,'tidewell',hair='brownhair',style='short'),['stand','walk','punch','down']),
 'ganger':(C('ganger',42,0.85,'skin_tan','leather',False,'denim',hair='blackhair',style='mohawk',extras=('belt','tattoos')),['stand','punch','down']),
 'ganger2':(C('ganger2',41,0.8,'skin_light','maroon',True,'denim',hair='redhair',style='short',extras=('beard',)),['stand','aim','shoot','down']),
 'masked':(C('masked',42,0.85,'skin_light','black',True,'black',style='hood',cap='black',extras=('mask',)),['stand','aim','shoot','down']),
 'suit':(C('suit',43,0.85,'skin_light','suit',True,'suit',hair='grayhair',style='short',extras=('glasses',)),['stand','aim','shoot','down']),
 'guard':(C('guard',43,0.9,'skin_brown','tidewell',True,'black',hair='blackhair',style='cap',cap='black',extras=('beard',)),['stand','aim','shoot','down']),
 'thug':(C('thug',44,1.0,'skin_brown','leather',False,'black',style='bald',extras=('belt',)),['stand','punch','down']),
 'borg':(C('borg',47,1.1,'metal','black',False,'black',style='bald',extras=('belt','goggles')),['stand','punch','down']),
 'worker':(C('worker',41,0.85,'skin_tan','hivis',True,'denim',hair='brownhair',style='cap',cap='hivis'),['stand','punch','down']),
 'firefighter':(C('firefighter',42,0.9,'skin_light','turnout',True,'turnout',style='hood',cap='helmet'),['stand','punch','down']),
 'medic':(C('medic',40,0.8,'skin_tan','green',True,'green',hair='brownhair',style='ponytail',extras=('stetho','bag')),['stand','punch','down']),
 'elder':(C('elder',38,0.75,'skin_pale','cardigan',True,'black',hair='whitehair',style='short'),['stand','punch','down']),
 'cop':(C('cop',43,0.9,'skin_light','navy',True,'black',hair='blackhair',style='cap',cap='navy',extras=('belt',)),['stand','aim','shoot','down']),
 'civilian':(C('civilian',40,0.8,'skin_brown','mustard',True,'denim',hair='blackhair',style='bob',extras=('glasses',)),['stand','punch','down']),
 'runner':(C('runner',39,0.75,'skin_light','redhood',True,'black',style='hood',cap='redhood'),['stand','punch','down']),
 'kid':(C('kid',30,0.6,'skin_tan','tanjacket',True,'denim',hair='brownhair',style='short'),['stand','punch','down']),
}
PBG={'dec':(40,52,70),'keys':(60,40,80),'rina':(56,60,44),'mateo':(66,56,40),'rooster':(70,40,36),'nico':(36,46,74),'dell':(70,50,40),'abbess':(40,60,80),'sayer':(50,58,66)}
out='/tmp/px/out'; os.makedirs(out+'/spr',exist_ok=True); os.makedirs(out+'/por',exist_ok=True)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from palette import remap
for name,(ch,wanted) in CAST.items():
    A=anims(ch,wanted)
    for a,img in A.items(): remap(img).save(f'{out}/spr/{name}_{a}.png')
    if name in PBG:
        f=ch.build({}); bb=f.getbbox(); top=bb[1]
        crop=f.crop((CX-11,top-3,CX+10,top+18))
        p=Image.new('RGBA',(21,21),PBG[name]+(255,)); p.alpha_composite(crop)
        q=Image.new('RGBA',(128,128),PBG[name]+(255,)); q.alpha_composite(p.resize((126,126),Image.NEAREST),(1,1))
        remap(q).save(f'{out}/por/{name}.png')
print(len(os.listdir(out+'/spr')),len(os.listdir(out+'/por')))
