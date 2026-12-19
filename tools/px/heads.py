"""Hand-pixeled head kit (v8). 15x17 grid. Face rows 3-16. Hair/cap overlays on top."""
FACE={
'normal':[
"...............","...............","...............",
".....OOOOO.....",
"...OOAAABBOO...",
"..OAAAABBBBCO..",
"..OAAABBBBBCO..",
".OAAABBBBBBCCO.",
".OABddBBBddCCO.",
".OABIEBBBEICCO.",
".OABBBBBCBBCCO.",
".OAABBBBCCBCCO.",
"..OABBBBBBBCO..",
"..OABBMMMBBCO..",
"...OBBBBBBCO...",
"....OBBBCCO....",
".....OOOOO....."],
'broad':[
"...............","...............","...............",
".....OOOOO.....",
"...OOAAABBOO...",
"..OAAAABBBBCO..",
"..OAAABBBBBCO..",
".OAAABBBBBBCCO.",
".OABddBBBddCCO.",
".OABIEBBBEICCO.",
".OABBBBBCBBCCO.",
".OAABBBBCCBCCO.",
".OAABBBBBBBCCO.",
".OABBBMMMBBCCO.",
"..OBBBBBBBBCO..",
"...OBBBBBCCO...",
"....OOOOOOO...."],
}
HAIR={
'backcap':{1:"....OOOOOOO....",2:"...OPPPQQQRO...",3:"..OPPPQQQQRRO..",4:"..OPPQQQQRRRO..",
  5:".OdRRRdddRRRRO.",6:".Ocb.c.b...bcO.",7:"Oc...........cO",8:"Oc...........cO",9:"Od...........dO",10:"Od...........dO",11:".O...........O."},
'short':{2:".....OOOOO.....",3:"...OObbbbbOO...",4:"..ObaabbbbccO..",5:".ObaabbbbbbccO.",6:".Obab.b...bccO.",7:".Ob.........cO."},
'mohawk':{0:"......OOO......",1:".....OaabO.....",2:"....OaabbcO....",3:"....OabbbcO....",4:".....abbbc.....",5:"......bbc......",6:"...C.......C...",7:"..C.........C.."},
'bob':{1:"....OOOOOOO....",2:"...ObaabbbbcO..",3:"..ObaabbbbbccO.",4:".ObaabbbbbbccdO",5:".ObabbbbbbbbcdO",6:".Obab.b...bccdO",
  7:"Obb.........cdO",8:"Obb.........cdO",9:"Obb.........cdO",10:"Obb.........cdO",11:"Obb.........cdO",12:"Obb.........cdO",13:".Obb.......cdO.",14:"..OO.......OO.."},
'ponytail':{2:".....OOOOO.....",3:"...OObbbbbOO...",4:"..ObaabbbbccO..",5:".ObaabbbbbbccO.",6:".Obab.b...bccOO",7:".Ob.........cbO",8:"............OcO",9:"............OcO",10:"............ObO",11:"............OcO",12:".............O."},
'bald':{4:"....aa.........",5:"...a..........."},
'hood':{1:"....OOOOOOO....",2:"...OPPPQQQRO...",3:"..OPPQQQQQRRO..",4:".OPPQQQQQQRRRO.",5:"OPPQRRRRRRRRRRO",
  6:"OPQ.........RRO",7:"OPQ.........RRO",8:"OPQ.........RRO",9:"OPQ.........RRO",10:"OPQ.........RRO",11:"OPQ.........RRO",12:"OPQ.........RRO",13:"OPQ.........RRO",14:"OPQ.........RRO",15:"OPQ.........RRO",16:"OPQQQQQQQQQQRRO"},
'cap':{1:"....OOOOOOO....",2:"...OPPPQQQRO...",3:"..OPPPQQQQRRO..",4:"..OPPQQQQQRRO..",5:".OPPQQQQQQRRRO.",6:"OPPPQQQQQQRRRRO",7:".OOOOOOOOOOOOO.",8:".Oc.........cO."},
'helmet':{0:".....OOOOO.....",1:"...OOPPQQRRO...",2:"..OPPPQQQQRRO..",3:".OPPPQQQQQRRRO.",4:".OPPQQQQQQRRRO.",5:"OPPQQQQQQQRRRRO",6:"PPPPQQQQQQRRRRR",7:"OOOOOOOOOOOOOOO"},
}
def compose(face,hair,ex=()):
    g=[list(r) for r in FACE[face]]
    for r,row in HAIR.get(hair,{}).items():
        for c,ch in enumerate(row):
            if ch!='.': g[r][c]=ch
    skin=set('ABC')
    if 'stubble' in ex:
        for r in range(12,16):
            for c in range(15):
                if g[r][c] in skin and g[r][c]!='M': g[r][c]='U' if c<8 else 'V'
    if 'beard' in ex:
        for r in range(12,16):
            for c in range(15):
                if g[r][c] in skin: g[r][c]='b' if c<8 else 'c'
        for c in range(15):
            if g[12][c] in ('b','c') and 5<=c<=9: g[12][c]='d'
    if 'mask' in ex:
        for r in range(12,16):
            for c in range(15):
                if g[r][c] in skin|{'M'}: g[r][c]='k' if c<8 else 'K'
    if 'goggles' in ex:
        row8=[c for c in range(15) if g[8][c] not in 'O.']
        for c in range(2,13): g[8][c]='g'
        for c,ch in zip(range(2,13),"gGGGgggGGGg"): g[9][c]=ch
    if 'glasses' in ex:
        for c in (3,4,5,9,10,11): g[9][c]='k' if c in (3,5,9,11) else g[9][c]
        for c in (3,4,5,6,7,8,9,10,11): g[8][c]='k' if c not in (6,7,8) else g[8][c]
        g[9][6]=g[9][8]='k'
    return [''.join(r) for r in g]
def small(rows):
    # narrower and shorter head for small people: drop center column 7 and nose row 11
    rows=[r[:7]+r[8:] for r in rows]
    return rows[:11]+rows[12:]
