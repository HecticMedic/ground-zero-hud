import sys,os,json; sys.path.insert(0,'/tmp/px')
import humanoid as Hm
from humanoid import *
from palette import remap
from heads import compose, small
from PIL import Image
G=72/46.0
Hm.CW,Hm.CH,Hm.CX,Hm.FEET=96,96,48,90
PAL.update({'gray':[(206,206,214),(162,164,176),(118,120,134),(80,82,96)],
 'green':[(120,170,110),(84,132,78),(58,96,56),(38,64,40)],'maroon':[(170,80,90),(128,52,64),(92,36,48),(60,24,34)],
 'mustard':[(226,190,90),(186,148,56),(140,108,40),(96,72,30)],
 'suit':[(110,112,124),(78,80,92),(56,58,68),(38,38,48)],'hivis':[(255,190,80),(236,140,40),(180,96,30),(120,60,24)],
 'turnout':[(214,190,110),(176,150,74),(130,108,50),(86,70,36)],'helmet':[(240,90,70),(200,50,40),(150,32,30),(100,22,24)],
 'grayhair':[(200,200,206),(160,160,170),(120,120,132),(84,84,96)],'whitehair':[(246,246,250),(214,214,224),(170,170,186),(120,120,140)],
 'scrubs':[(140,190,220),(100,154,196),(70,116,160),(46,80,120)],'cardigan':[(176,150,120),(140,114,88),(104,82,62),(70,54,44)],
 'redhood':[(220,80,80),(176,50,52),(130,34,40),(86,24,30)],'metal':[(200,210,222),(150,160,176),(104,112,130),(70,74,90)],
 'tidewell':[(150,160,170),(112,122,134),(80,88,100),(54,60,70)]})
# name: H, bulk, skin, top, sleeves, pants, hair-pal, head-style, face, head extras, cap-pal, body extras, anims
CAST={
 'dec':(72,1.3,'skin','gray',False,'pants','hair','backcap','broad',('stubble',),'cap',('traps','belt','cargo','seams','sleeve_tats'),['stand','walk','punch','kick','block','down']),
 'keys':(58,0.68,'skin_pale','jacket',True,'black','khair','bob','normal',('goggles',),None,('deck',),['stand','walk','aim','shoot','down']),
 'rina':(59,0.72,'skin_light','jacket',True,'black','brownhair','ponytail','normal',(),None,('vest','crutches','stumpL'),['crutch','down']),
 'mateo':(65,0.88,'skin_tan','tanjacket',True,'black','blackhair','short','normal',('beard',),None,('rifle',),['stand','walk','aim','shoot','down']),
 'rooster':(64,0.85,'skin_light','leather',True,'denim','redhair','mohawk','normal',(),None,(),['stand','walk','aim','shoot','down']),
 'nico':(62,0.7,'skin_brown','navy',True,'black','blackhair','short','normal',(),None,('stetho','bag'),['stand','walk','aim','shoot','down']),
 'dell':(62,0.9,'skin_light','leather',True,'black','grayhair','bald','normal',('beard',),None,(),['stand','walk','aim','shoot','down']),
 'abbess':(58,0.75,'skin_brown','cardigan',True,'scrubs','whitehair','bob','normal',(),None,(),['stand','walk','punch','down']),
 'sayer':(71,1.0,'skin_light','tidewell',True,'tidewell','brownhair','short','broad',(),None,(),['stand','walk','punch','down']),
 'ganger':(65,0.85,'skin_tan','leather',False,'denim','blackhair','mohawk','normal',(),None,('belt','tattoos'),['stand','punch','down']),
 'ganger2':(64,0.8,'skin_light','maroon',True,'denim','redhair','short','normal',('beard',),None,(),['stand','aim','shoot','down']),
 'masked':(65,0.85,'skin_light','black',True,'black','blackhair','hood','normal',('mask',),'black',(),['stand','aim','shoot','down']),
 'suit':(66,0.85,'skin_light','suit',True,'suit','grayhair','short','normal',('glasses',),None,(),['stand','aim','shoot','down']),
 'guard':(67,0.9,'skin_brown','tidewell',True,'black','blackhair','cap','normal',('beard',),'black',(),['stand','aim','shoot','down']),
 'thug':(68,1.0,'skin_brown','leather',False,'black','blackhair','bald','broad',('stubble',),None,('belt',),['stand','punch','down']),
 'borg':(72,1.1,'metal','black',False,'black','blackhair','bald','broad',('goggles',),None,('belt',),['stand','punch','down']),
 'worker':(64,0.85,'skin_tan','hivis',True,'denim','brownhair','cap','normal',(),'hivis',(),['stand','punch','down']),
 'firefighter':(66,0.9,'skin_light','turnout',True,'turnout','brownhair','helmet','normal',(),'helmet',(),['stand','punch','down']),
 'medic':(61,0.8,'skin_tan','green',True,'green','brownhair','ponytail','normal',(),None,('stetho','bag'),['stand','punch','down']),
 'elder':(60,0.75,'skin_pale','cardigan',True,'black','whitehair','short','normal',(),None,(),['stand','punch','down']),
 'cop':(66,0.9,'skin_light','navy',True,'black','blackhair','cap','normal',(),'navy',('belt',),['stand','aim','shoot','down']),
 'civilian':(61,0.8,'skin_brown','mustard',True,'denim','blackhair','bob','normal',('glasses',),None,(),['stand','punch','down']),
 'runner':(62,0.75,'skin_light','redhood',True,'black','blackhair','hood','normal',(),'redhood',(),['stand','punch','down']),
 'kid':(48,0.6,'skin_tan','tanjacket',True,'denim','brownhair','short','normal',(),None,(),['stand','punch','down']),
}
OUTC=(36,22,40)
def head_img(name,c):
    H,bulk,skin,top,sl,pants,hair,style,face,hx,cap,bx,an=c
    rows=compose(face,style,hx)
    if H<=60: rows=small(rows)
    S,Hr=PAL[skin],PAL[hair]; Cp=PAL[cap] if cap else PAL['cap']
    lip=tuple(int(v*0.82) for v in S[3])
    stub=tuple((a*2+b)//3 for a,b in zip(S[1],Hr[2])); stub2=tuple((a*2+b)//3 for a,b in zip(S[2],Hr[3]))
    L={'O':OUTC,'A':S[0],'B':S[1],'C':S[2],'D':S[3],'M':lip,'a':Hr[0],'b':Hr[1],'c':Hr[2],'d':Hr[3],
       'P':Cp[0],'Q':Cp[1],'R':Cp[2],'E':(24,16,26),'I':(72,140,132) if name=='dec' else (90,70,60),
       'U':stub,'V':stub2,'k':(30,26,38),'K':(18,14,24),'g':(20,96,120),'G':(120,236,248)}
    if name in ('keys',): L['I']=(60,60,80)
    im=Image.new('RGBA',(len(rows[0]),len(rows)),(0,0,0,0)); px=im.load()
    for y,r in enumerate(rows):
        for x,ch in enumerate(r):
            if ch in L: px[x,y]=L[ch]+(255,)
    return im, (11 if H>60 else 10)
def scale_pose(p):
    q={}
    for k_,v in p.items():
        if isinstance(v,tuple) and len(v)==2 and all(isinstance(t,(int,float)) for t in v):
            if k_.startswith('elb') or k_.startswith('hand'): q[k_]=(v[0]*G,v[1])
            else: q[k_]=(v[0]*G,v[1]*G)
        elif k_ in ('LEAN','HDX'): q[k_]=v*G
        elif k_ in ('BOB','HDY'): q[k_]=round(v*G)
        else: q[k_]=v
    return q
def make(name,c):
    H,bulk,skin,top,sl,pants,hair,style,face,hx,cap,bx,an=c
    ch=Char(name,H,bulk*G,skin,top,sl,pants,hair=hair,style='bald',cap=cap or 'cap',extras=bx)
    ch.hipU,ch.shU,ch.wU,ch.hdU,ch.waistW=20.5,35.5,22.5,41.5,6.6
    hd,anchor=head_img(name,c)
    def frame(pose,with_head=True):
        q=scale_pose(pose); q['NOHEAD']=True
        body=ch.build(q); hxp,hyp,_=ch.last_head
        hl=Image.new('RGBA',(96,96),(0,0,0,0))
        hl.alpha_composite(hd,(int(round(hxp))-hd.width//2,int(round(hyp))-anchor))
        return body,hl
    bodies,heads,tags=[],[],[]
    for a in an:
        st=len(bodies)
        if a=='down':
            b,h=frame(POSES['hurt'][0]); full=b.copy(); full.alpha_composite(h)
            b2,h2=frame({'handL':(-6,4),'handR':(6,4)}); full2=b2.copy(); full2.alpha_composite(h2)
            for img,deg in ((full,0),(full,45),(full2,90)):
                bodies.append(rotate_down(img,-deg)); heads.append(Image.new('RGBA',(96,96),(0,0,0,0)))
        else:
            ps=POSES['stand'] if a=='crutch' else POSES[a]
            for p in ps:
                b,h=frame(p); bodies.append(b); heads.append(h)
        tags.append((a,st+1,len(bodies)))
    return bodies,heads,tags
OUT='/mnt/user-data/outputs/v8'; os.makedirs(OUT,exist_ok=True)
meta={}
only=os.environ.get('ONLY')
for name,c in CAST.items():
    if only and name not in only.split(','): continue
    bodies,heads,tags=make(name,c)
    n=len(bodies); sb=Image.new('RGBA',(96*n,96)); sh=Image.new('RGBA',(96*n,96))
    for i,(b,h) in enumerate(zip(bodies,heads)): sb.alpha_composite(b,(i*96,0)); sh.alpha_composite(h,(i*96,0))
    remap(sb).save(f'{OUT}/{name}_body.png'); remap(sh).save(f'{OUT}/{name}_head.png')
    meta[name]=tags
json.dump(meta,open(f'{OUT}/meta.json','w'))
print(len(meta),'chars')
