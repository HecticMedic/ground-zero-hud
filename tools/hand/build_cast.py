import sys,json,os; sys.path.insert(0,'/tmp/hand'); sys.path.insert(0,'/tmp/px')
from hcast import *
CAST={
 'keys':Char('keys',58,0.70,0.66,0.56,0.62,'pale','jacket',True,'black','purple','bob',hx=('goggles',),extras=('deck',)),
 'rina':Char('rina',59,0.68,0.64,0.54,0.6,'light','jacket',True,'black','brown','ponytail',extras=('vest','crutches','stumpL')),
 'mateo':Char('mateo',65,0.84,0.8,0.68,0.74,'tan','tan',True,'black','black','short',hx=('beard',)),
 'rooster':Char('rooster',64,0.82,0.78,0.66,0.72,'light','leather',True,'denim','red','mohawk'),
 'nico':Char('nico',62,0.72,0.68,0.58,0.64,'brown','navy',True,'black','black','short',extras=('stetho','bag')),
}
WALK=[{'legs':{-1:(4,0,0),1:(-3,0,3)},'arms':{-1:(-8,10),1:(10,15)},'LEAN':1},{'BOB':-1,'legs':{1:(0,0,1)}},
      {'legs':{-1:(-3,0,3),1:(4,0,0)},'arms':{-1:(10,15),1:(-8,10)},'LEAN':-1},{'BOB':-1,'legs':{-1:(0,0,1)}}]
def aim_pose(ch,gun='pistol',flash=False,kick=0):
    sh=ch.sh(1); arm_len=(abs(ch.elv(1)[1])+abs(R.FIST_C[1]*ch.s))
    if gun=='rifle':
        tR=(sh[0]+arm_len*0.55,sh[1]+2); tL=(tR[0]+9,tR[1]-1)
    else:
        tR=(sh[0]+arm_len*0.92,sh[1]+1); tL=(tR[0]-3,tR[1]+2)
    bR=solve(ch,1,(tR[0]-kick,tR[1]-kick*0.5)); bL=solve(ch,-1,tL)
    return {'arms':{1:(bR[1],bR[2]),-1:(bL[1],bL[2])},'gun':gun,'flash':flash,'LEAN':-kick,'order':['legs','torso','arms','head','gun']}
def anims(name,ch):
    out={}
    if name=='rina':
        out['crutch']=[{'arms':{-1:(10,-6),1:(10,-6)},'order':['legs','crutch','torso','arms','head']},
                       {'arms':{-1:(10,-6),1:(10,-6)},'BOB':-1,'order':['legs','crutch','torso','arms','head']}]
    else:
        out['stand']=[{},{'BOB':-1}]
        out['walk']=WALK
        g='rifle' if name=='mateo' else 'pistol'
        out['aim']=[aim_pose(ch,g)]
        out['shoot']=[aim_pose(ch,g),aim_pose(ch,g,True,2),aim_pose(ch,g)]
    return out
OUTD='/tmp/hand/cast'; os.makedirs(OUTD,exist_ok=True); meta={}
only=os.environ.get('ONLY')
for name,ch in CAST.items():
    if only and name not in only.split(','): continue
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
