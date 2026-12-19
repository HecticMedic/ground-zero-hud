import os, shutil, glob
G = '/home/claude/gz2/'; R = '/home/claude/ground-zero-hud/'
for f in glob.glob(G + 'out2/*.png'): shutil.copy(f, R + 'spr/' + os.path.basename(f))
WPN = dict(keys='pistol', mateo='rifle', rooster='shotgun', nico='pistol', dell='shotgun', agnes='pistol', dec='pistol')
for w, wp in WPN.items():
    for pose in ('aim', 'shoot'): shutil.copy(G + f'out2/{w}_{wp}_{pose}.png', R + f'spr/{w}_{pose}.png')
shutil.copy(G + 'out2/rina_stand.png', R + 'spr/rina_crutch.png')
for old, new, wp in (('ganger', 'ganger1', 'pistol'), ('masked', 'saint1', 'pistol'), ('suit', 'suit1', 'pistol'), ('guard', 'soldier1', 'rifle'), ('thug', 'ganger3', 'pistol'), ('borg', 'borg1', 'pistol'), ('cop', 'soldier2', 'rifle')):
    for f in glob.glob(R + f'spr/{old}_*.png'):
        pose = os.path.basename(f)[len(old) + 1:-4]; mv = {'aim': f'{wp}_aim', 'shoot': f'{wp}_shoot'}.get(pose, pose)
        src = G + f'out2/{new}_{mv}.png'
        if os.path.exists(src): shutil.copy(src, f)
for f in glob.glob(G + 'por2/*.png'): shutil.copy(f, R + 'por/' + os.path.basename(f))
for f in ('rigx2', 'heads2', 'gen', 'por2', 'sync_repo'): shutil.copy(G + f + '.py', R + 'tools/hd/')
