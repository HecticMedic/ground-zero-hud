import sys; sys.path.insert(0,'/tmp/px')
from sprite import *
def dec():
    s=Spr(36,46)
    s.add(s.C(14,31,13.5,40,3.3),'pants'); s.add(s.C(22,31,22.5,40,3.3),'pants')
    s.add(s.R(9,39,17,45,1.5),'boot'); s.add(s.R(19,39,27.5,45,1.5),'boot')
    s.add(s.P([(10,25),(26,25),(25.5,32),(10.5,32)]),'pants')
    s.add(s.P([(8.5,14),(27.5,14),(25.5,26),(10.5,26)]),'tank')
    s.add(s.R(10,24.5,26,27.5,0.8),'belt')
    s.add(s.R(14.5,10,21.5,15,1.5),'skin')
    for sx in (-1,1):
        cx=18+sx*9.0
        arm=s.P([(cx-sx*2.6,14.6),(cx+sx*3.2,15.2),(cx+sx*3.6,19),(cx+sx*3.4,24),(cx+sx*3.6,28),(cx+sx*3.0,31),(cx-sx*1.4,31),(cx-sx*1.8,27),(cx-sx*2.0,23),(cx-sx*2.6,18.5)])
        s.add(arm|s.E(cx+sx*.3,16.4,3.0,2.4),'skin')
        s.add(s.E(cx+sx*.8,32.4,3.0,2.5),'skin')
    s.add(s.E(18,7.5,5.8,6)|s.P([(12.5,7.5),(23.5,7.5),(22.5,12.5),(18,14.5),(13.5,12.5)]),'skin')
    s.add(s.E(12.6,7.5,1.3,2.2),'hair'); s.add(s.E(23.4,7.5,1.3,2.2),'hair'); s.add(s.E(18,3.4,6.4,2.4),'hair')
    s.add(s.mask(lambda d:d.chord([11.6*S,-1.2*S,24.4*S,9.5*S],180,360,fill=255)),'cap')
    s.add(s.P([(12.5,3.5),(6.5,5.2),(6.5,6.4),(13,5.8)]),'cap')
    D=[]
    # face: eyes, brows, mouth, stubble line
    D+= [(16,8,(30,20,30)),(20,8,(30,20,30)),(15,7,(58,50,72)),(16,7,(58,50,72)),(20,7,(58,50,72)),(21,7,(58,50,72)),(17,11,(150,84,82)),(18,11,(150,84,82)),(19,11,(150,84,82)),(18,9,(204,132,104))]
    # tank neckline
    D+= [(x,14,(240,182,140)) for x in range(16,21)]
    # buckle
    D+= [(17,25,(226,204,120)),(18,25,(226,204,120)),(17,26,(190,160,90)),(18,26,(190,160,90))]
    # tattoos: one bold piece each arm
    for cx in (9,27):
        D+= [(cx,19,(200,56,52)),(cx+1,19,(200,56,52)),(cx,20,(46,54,104)),(cx+1,21,(64,170,160)),(cx,27,(200,56,52)),(cx,28,(220,180,60))]
    # elbow creases + bicep line
    D+= [(8,24,(204,132,104)),(9,24,(204,132,104)),(28,24,(204,132,104)),(29,24,(204,132,104)),(10,20,(204,132,104)),(26,20,(204,132,104))]
    # chrome seams
    for cx in (9,28): D+=[(cx,26,(224,236,248)),(cx+1,26,(140,150,170))]
    # knuckles
    for cx in (8,28): D+=[(cx-1,32,(204,132,104)),(cx,32,(204,132,104)),(cx+1,32,(204,132,104))]
    return s.render(D)
def keys():
    s=Spr(28,38)
    s.add(s.C(11.5,25,11.5,33,2.3),'black'); s.add(s.C(16.5,25,16.5,33,2.3),'black')
    s.add(s.R(8,32,14,37,1.4),'boot'); s.add(s.R(14.5,32,20.5,37,1.4),'boot')
    s.add(s.P([(7.5,13.5),(20.5,13.5),(20,26),(8,26)]),'jacket')
    s.add(s.R(11.5,11,16.5,14,1),'skin')
    s.add(s.C(6.5,16,5.8,24,1.9),'jacket'); s.add(s.C(21.5,16,22.2,24,1.9),'jacket')
    s.add(s.E(5.8,25.5,1.9,1.7),'skin'); s.add(s.E(22.2,25.5,1.9,1.7),'skin')
    s.add(s.R(19.5,23.5,25,27.5,0.6),'black')    # deck
    s.add(s.E(14,7.5,5.8,6.1),'skin')
    s.add(s.mask(lambda d:(d.chord([7.8*S,1.0*S,20.2*S,11*S],180,360,fill=255),d.rounded_rectangle([7.8*S,5*S,10.2*S,13*S],S,fill=255),d.rounded_rectangle([17.8*S,5*S,20.2*S,13*S],S,fill=255),d.polygon([(10*S,5*S),(15*S,5*S),(12*S,7*S)],fill=255))),'khair')
    s.add(s.R(10,7.2,18,9.2,0.8),'goggle')
    D=[(13,11,(150,84,82)),(14,11,(150,84,82)),(11,10,(240,150,140)),(17,10,(240,150,140))]
    D+=[(x,24,(64,216,232)) for x in (21,22,23)]   # deck screen
    D+=[(x,19,(46,46,60)) for x in range(10,19)]   # jacket seam
    return s.render(D)
d=dec(); k=keys(); d.save('/tmp/px/dec40.png'); k.save('/tmp/px/keys40.png')
big=Image.new('RGBA',(d.width*10+k.width*10+40,d.height*10),(52,44,60,255))
big.alpha_composite(d.resize((d.width*10,d.height*10),Image.NEAREST),(0,0))
big.alpha_composite(k.resize((k.width*10,k.height*10),Image.NEAREST),(d.width*10+40,(d.height-k.height)*10))
big.save('/tmp/px/cast_big.png')
