"""Photo finish for photo.py renders: white balance, contrast, lens falloff, light grain, then webp at two sizes.
Reads r-<name>.png from the folder given: python3 finish.py RENDERS [name ...]
Set OUT=folder to save somewhere other than the live site images, for a preview."""
import os, sys
import numpy as np
from PIL import Image
S=sys.argv[1].rstrip('/')+'/'; P=os.path.join(os.environ.get('OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','public','img','product'),''); rng=np.random.default_rng(3)
for k in sys.argv[2:] or ('runner','business','trades','delivery','carry'):                      # light lens falloff and fine film grain, like a camera file
    a=np.asarray(Image.open(S+'r-'+k+'.png').convert('RGB')).astype(float)/255; h,w,_=a.shape; y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]
    a*=np.array({'runner':(1.03,1.06,1.12),'business':(1.16,1.22,1.36),'trades':(1.10,1.14,1.20),'delivery':(1.16,1.24,1.38),'carry':(1.10,1.18,1.34)}.get(k,(1.03,1.06,1.12)))          # gym, office, site and parcels share the runner's balance
    a=np.where(a>.8,.8+.2*np.tanh((a-.8)/.2),a); a=np.clip(a,0,1); a=a*.55+(a*a*(3-2*a))*.45; l=a@np.array([.3,.59,.11]); a=l[...,None]+(a-l[...,None])*1.12
    d=np.clip((.20-l)/.20,0,1)[...,None]; a+=d*np.array([-.012,.006,.030])              # cool shadows, so the navy reads navy
    a*=(1-.13*np.clip((x*x+y*y)/2,0,1)**1.4)[...,None]; g=rng.normal(0,1,(h,w)); g=(g+np.roll(g,1,0)+np.roll(g,1,1))/1.73; a+=(g*.005)[...,None]
    im=Image.fromarray((np.clip(a,0,1)*255).astype('uint8')); im.save(P+'photo-'+k+'.webp',quality=86,method=6)
    if k!='carry': im.resize((720,720),Image.LANCZOS).save(P+'photo-'+k+'-720.webp',quality=83,method=6)
if not os.environ.get('OUT'): im=Image.open(P+'pack-gym-bag.webp').convert('RGB'); im.resize((720,720),Image.LANCZOS).save(P+'pack-gym-bag-720.webp',quality=83,method=6)
