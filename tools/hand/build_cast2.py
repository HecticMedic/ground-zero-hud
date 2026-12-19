import sys,json,os; sys.path.insert(0,'/tmp/hand'); sys.path.insert(0,'/tmp/px')
from hcast2 import *
from PIL import Image
CAST={
 'keys':Body('keys',58,dict(sh=9.0,ch=8.6,wa=7.0,hp=8.6,ua=2.7,el=2.3,wr=1.9,th=3.9,kn=2.9,an=2.3,slump=1,headdrop=1,neck=2.4,armout=2),'pale','jacket',True,'black','purple','bob',hx=('goggles',),extras=('deck',)),
 'rina':Body('rina',59,dict(sh=8.6,ch=8.0,wa=6.2,hp=7.4,ua=2.4,el=2.0,wr=1.7,th=3.5,kn=2.6,an=2.1,neck=2.3,armout=4),'light','jacket',True,'black','brown','ponytail',extras=('vest','crutches','stumpL')),
 'mateo':Body('mateo',65,dict(sh=12.0,ch=11.2,wa=8.8,hp=9.6,ua=3.3,el=2.8,wr=2.3,th=4.6,kn=3.4,an=2.8,neck=3.2,leglen=1.04),'tan','tan',True,'black','black','short',hx=('beard',),extras=('tacvest',)),
 'rooster':Body('rooster',64,dict(sh=13.0,ch=13.2,wa=14.0,hp=12.6,ua=4.0,el=3.5,wr=2.9,th=5.6,kn=4.2,an=3.4,belly=1,neck=4.0,stance=3,leglen=0.95,armout=5),'light','leather',True,'denim','red','mohawk',extras=('chain',)),
 'nico':Body('nico',62,dict(sh=9.8,ch=9.0,wa=7.2,hp=8.2,ua=2.6,el=2.2,wr=1.9,th=3.7,kn=2.8,an=2.3,slump=1,neck=2.6,armlen=1.08,leglen=1.04,headx=1),'brown','navy',True,'black','black','short',extras=('stetho','bag')),
}
WALK=[{'legs':{-1:(4,0,0),1:(-3,0,3)},'arms':{-1:(-6,10),1:(10,15)},'LEAN':1},{'BOB':-1,'legs':{1:(0,0,1)}},
      {'legs':{-1:(-3,0,3),1:(4,0,0)},'arms':{-1:(10,15),1:(-6,10)},'LEAN':-1},{'BOB':-1,'legs':{-1:(0,0,1)}}]
def aim_pose(ch,gun='pistol',flash=False,kick=0):
    sh=ch.sh(1); L=ch.Lu+ch.Lf+ch.fr
    tR=(sh[0]+L*(0.55 if gun=='rifle' else 0.93),sh[1]+(2 if gun=='rifle' else 1))
    bR=solve(ch,1,(tR[0]-kick,tR[1]-kick*0.5)); bL=solve(ch,-1,(CX+2,ch.Y(50)))
    return {'arms':{1:(bR[1],bR[2]),-1:(bL[1],bL[2])},'gun':gun,'flash':flash,'LEAN':-kick,'order':['legs','torso','arms','head','gun']}
def anims(name,ch):
    out={}
    if name=='rina':
        out['crutch']=[{'arms':{-1:(12,-4),1:(12,-4)},'order':['legs','crutch','torso','arms','head']},
                       {'arms':{-1:(12,-4),1:(12,-4)},'BOB':-1,'order':['legs','crutch','torso','arms','head']}]
    else:
        out['stand']=[{},{'BOB':-1}]; out['walk']=WALK
        g='rifle' if name=='mateo' else 'pistol'
        out['aim']=[aim_pose(ch,g)]; out['shoot']=[aim_pose(ch,g),aim_pose(ch,g,True,2),aim_pose(ch,g)]
    return out
OUTD='/tmp/hand/cast2'; os.makedirs(OUTD,exist_ok=True); meta={}
for name,ch in CAST.items():
    frames=[];tags=[]
    for a,ps in anims(name,ch).items():
        st=len(frames)
        for p in ps:
            f=pose(ch,p); bb=f.getbbox()
            if bb and bb[2]>=95:
                g=Image.new('RGBA',(96,96)); g.alpha_composite(f.crop((bb[2]-94,0,96,96)),(0,0)); f=g
            frames.append(f)
        tags.append((a,st+1,len(frames)))
    hurt=pose(ch,{'arms':{-1:(55,20),1:(50,25)},'LEAN':-3,'HDX':-1,'legs':{-1:(6,0,0),1:(8,0,0)},'order':['legs','torso','arms','head']})
    limp=pose(ch,{'arms':{-1:(6,10),1:(6,10)},'legs':{-1:(3,0,0),1:(3,0,0)},'order':['legs','torso','arms','head']})
    st=len(frames); frames+=[rotate_down(hurt,0),rotate_down(hurt,-45),rotate_down(limp,-90)]; tags.append(('down',st+1,len(frames)))
    sheet=Image.new('RGBA',(96*len(frames),96))
    for i,f in enumerate(frames): sheet.alpha_composite(f,(i*96,0))
    sheet.save(f'{OUTD}/{name}_sheet.png'); meta[name]=tags
json.dump(meta,open(f'{OUTD}/meta.json','w')); print(meta)
