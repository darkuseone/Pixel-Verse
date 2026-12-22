"""Faces large: every hero x 6 expressions (open / closed mouth). python3 .../check_faces.py out.png — mouth is one solid shape, never off the face; brows do not poke through hair or hats."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'engine'))
import numpy as np
from PIL import Image
from props import ddpix as DP, ddcast as C
H=dict(ron=63,linda=69,fenwick=54,kay=60,chad=80,tinsel=20)
rows=[]
for n,ex in (('ron',['shout','deadpan','glare','grin','cry','smug']),('linda',['shout','deadpan','smile','grin','sad','bored']),('fenwick',['beaming','smug','deadpan','grin','sad','shout']),('tinsel',['noir','smug','deadpan','grin','sad','shout'])):
    r=[]
    for i,e in enumerate(ex):
        s=13; r.append(DP.render(getattr(C,n),s=s,bg=(120,128,140),size=(380,380),at=(160,int(190+H[n]*s)),expr=e,mouth_=[.95,0,0,0,0,.5][i]))
    rows.append(np.concatenate(r,1))
Image.fromarray(np.concatenate(rows,0)).save(sys.argv[1])
