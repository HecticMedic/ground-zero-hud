"""Copy the rendered v9 art into the repo under the names the engine and the old data expect."""
import os, shutil, glob
from PIL import Image
G = '/home/claude/gz2/'; R = '/home/claude/ground-zero-hud/'
names = sorted({os.path.basename(f)[:-10] for f in glob.glob(G + 'out2/*_stand.png')})
for f in glob.glob(G + 'out2/*.png'): shutil.copy(f, R + 'spr/' + os.path.basename(f))
WPN = dict(mateo='rifle', rooster='shotgun', dell='shotgun', soldier1='rifle', soldier2='rifle', soldier3='rifle')
for w in names:                                                  # old-style short names: X_aim, X_shoot
    wp = WPN.get(w, 'pistol')
    for pose in ('aim', 'shoot'): shutil.copy(G + f'out2/{w}_{wp}_{pose}.png', R + f'spr/{w}_{pose}.png')
shutil.copy(G + 'out2/rina_stand.png', R + 'spr/rina_crutch.png')
ALIAS = dict(abbess='agnes', ganger='ganger1', masked='saint1', suit='suit1', guard='soldier1', thug='ganger3', borg='borg1', cop='soldier2')
for old, new in ALIAS.items():
    for f in glob.glob(R + f'spr/{new}_*.png'): shutil.copy(f, R + f'spr/{old}_' + os.path.basename(f)[len(new) + 1:])
    shutil.copy(G + f'por2/{new}.png', R + f'por/{old}.png')
for f in glob.glob(G + 'por2/*.png'): shutil.copy(f, R + 'por/' + os.path.basename(f))
BG = dict(station='station2', okoro='okoro', dell='dell', counter='dell', kitchen='kitchen', docks='docks2', agnes='agnes')
for n in ('bay', 'alley', 'street'):
    for v in ('', '_day', '_rain', '_fire'): BG[n + v] = n + v
for n in ('roof', 'kess', 'pumphouse', 'terminal', 'market', 'achebe'): BG[n] = n
for dst, src in BG.items(): Image.open(G + f'bg_{src}.png').convert('RGB').resize((640, 360), Image.NEAREST).save(R + f'bg/{dst}.png')
for f in ('rig2', 'rigx2', 'heads2', 'gen', 'por2', 'kit', 'bg_more', 'sync_repo'): shutil.copy(G + f + '.py', R + 'tools/hd/')
print(len(names), 'characters;', len(glob.glob(R + 'spr/*.png')), 'strips;', len(glob.glob(R + 'bg/*.png')), 'backdrops')
