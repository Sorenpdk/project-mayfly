import os,sys,pickle,numpy as np,trimesh,time
os.environ.setdefault('S','.35')
from grip import *
t0=time.time();front,back,sw,vib,LS,O=build();print('built',round(time.time()-t0),flush=True)
FR=front-sw;BR=back+vib;FL_=front.mirror((1,0,0));BL=back.mirror((1,0,0))
cb=clampbar();cbs=[cb,cb.rotate((0,0,180)).translate((2*GX,2*GY,0))]
P={'grip_front_right':FR,'grip_back_right':BR,'grip_front_left':FL_,'grip_back_left':BL}
for i,c in enumerate(cbs):P[f'clamp_r{i}']=c;P[f'clamp_l{i}']=c.mirror((1,0,0))
def tm(o):me=o.to_mesh();return trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts),process=True)
M={k:tm(v) for k,v in P.items()}
import grip;pickle.dump({'M':M,'LS':LS,'VIBZ':grip.VIBZ},open('grips.pkl','wb'))
for k,v in P.items():print(k,round(v.volume()/1000,2),'cm3 pieces',len(v.decompose()),'watertight',M[k].is_watertight)
print('screws:')
for q in LS:
    if len(q)==4:x,y,z,zt=q;print(f'  lug  ({x:5.1f},{y:6.1f}) countersunk, head flush at {z+.4:6.1f}, length to tip -27.4: {-27.4-(z+.4):4.1f} mm')
    else:x,y,z,zt,seat,L=q;print(f'  joint({x:5.1f},{y:6.1f}) M3x{L} socket head, seat {seat:6.1f}, outer surface {z:6.1f}, recess {seat-z:4.1f} mm deep')
