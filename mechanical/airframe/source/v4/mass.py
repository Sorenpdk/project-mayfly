import trimesh,numpy as np,sys,gc
from scipy import ndimage
N=('upper_front','upper_rear','battery_hatch','belly_rear','visor','clamp_front_right','clamp_front_left','arm_front_right','arm_front_left','arm_rear_right','arm_rear_left')
def run(d,wall=1.26,inf=.10,v=True):
    tot=0
    for n in N:
        m=trimesh.load(f'{d}/asm_{n}.stl');q=np.pad(m.voxelized(.5).fill().matrix,1);gc.collect();e=(ndimage.distance_transform_edt(q)*.5).astype(np.float32)
        s=((e>0)&(e<=wall)).sum()/q.sum();g=(s+inf*(1-s))*m.volume/1000*1.27;tot+=g
        if v:print(f'{n:18s} {g:5.1f} g  volume {m.volume/1000:5.1f} cm3  solid skin {s:4.0%}')
    print(d,'sum',round(tot,1),'g');return tot
if __name__=='__main__':run(sys.argv[1])
