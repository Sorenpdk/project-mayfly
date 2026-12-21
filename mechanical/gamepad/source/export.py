import pickle,trimesh,numpy as np,os,glob,shutil,zipfile,subprocess
from grip import GX,GY,FL,FZ,BODY,TX,TY,VIB,SP
R=pickle.load(open('grips.pkl','rb'));M=R['M'];VZ=R['VIBZ']
REPO='/mnt/user-data/outputs/project-mayfly/mechanical/gamepad/';G=REPO+'grips/';os.makedirs(G,exist_ok=True)
GREY=(158,166,179);DK=(52,56,64);OR=(237,140,26);RED=(205,25,25);CAP=(43,48,56);METAL=(170,172,178);BLK=(25,25,28);CL=(212,128,40)
def col(m,c):m=m.copy();m.visual=trimesh.visual.ColorVisuals(m,face_colors=np.tile(np.r_[c,255],(len(m.faces),1)));return m
def mir(m):m=m.copy();m.vertices[:,0]*=-1;m.invert();return m
def T(m,d):m=m.copy();m.apply_translation(d);return m
cb={n:trimesh.load(f'cb_{n}.stl') for n in('centre_front','centre_back','battery_door','kill_ring','kill_cap')}
caps=[trimesh.load(f'cb_cap{i}.stl') for i in range(6)]
def gimbal():
    a=trimesh.creation.box((2*FL[0],2*FL[1],FZ[1]-FZ[0]));a.apply_translation((GX,GY,(FZ[0]+FZ[1])/2))
    b=trimesh.creation.box((2*BODY,2*BODY,25));b.apply_translation((GX,GY,FZ[0]-12.5))
    s=trimesh.creation.cylinder(2.2,26);s.apply_translation((GX,GY,FZ[1]+13-4))
    k=trimesh.creation.cylinder(4.8,7,sections=40);k.apply_translation((GX,GY,16))
    d=trimesh.creation.icosphere(3,14.5);d.apply_translation((GX,GY,-6));d=d.slice_plane((0,0,FZ[1]),(0,0,1))
    return [col(a,BLK),col(b,(70,72,78)),col(s,METAL),col(k,BLK)]
def switch():
    b=trimesh.creation.box((12.8,7,9.4));b.apply_translation((TX,TY,-9.3))
    u=trimesh.creation.cylinder(3.0,10,sections=40);u.apply_translation((TX,TY,-.6))
    l=trimesh.creation.cylinder(1.4,12,sections=24);l.apply_translation((TX,TY,9))
    return [col(b,(40,90,170)),col(u,METAL),col(l,METAL)]
vib=trimesh.creation.cylinder(5,2.7,sections=40);vib.apply_translation((*VIB,VZ+1.35))
def parts(ex=False):
    o=[]
    e=lambda d:d if ex else (0,0,0)
    o.append(('centre_front',T(col(cb['centre_front'],GREY),e((0,0,35)))))
    o.append(('centre_back',T(col(cb['centre_back'],GREY),e((0,0,-35)))))
    o.append(('battery_door',T(col(cb['battery_door'],OR),e((0,0,-80)))))
    o.append(('kill_ring',T(col(cb['kill_ring'],GREY),e((0,0,55)))))
    o.append(('kill_cap',T(col(cb['kill_cap'],RED),e((0,0,70)))))
    for i,c in enumerate(caps):o.append((f'button_cap_{i+1}',T(col(c,CAP),e((0,0,62)))))
    for s,n in((1,'right'),(-1,'left')):
        f=lambda m:m if s>0 else mir(m)
        o.append((f'grip_front_{n}',T(col(M[f'grip_front_{n}'],DK),e((s*60,0,40)))))
        o.append((f'grip_back_{n}',T(col(M[f'grip_back_{n}'],DK),e((s*60,0,-45)))))
        for i in range(2):o.append((f'gimbal_clamp_{n}_{i+1}',T(col(M[f'clamp_{n[0]}{i}'],CL),e((s*60,0,-22)))))
        for j,g in enumerate(gimbal()):o.append((f'gimbal_{n}_placeholder_{j}',T(f(g),e((s*60,0,8)))))
    for j,g in enumerate(switch()):o.append((f'arm_switch_{j}',T(g,e((60,0,8)))))
    o.append(('vibration_motor',T(col(vib,(150,150,155)),e((60,0,-30)))))
    return o
for fn,ex in(('gamepad_assembled.glb',False),('gamepad_exploded.glb',True)):
    sc=trimesh.Scene()
    for n,m in parts(ex):m=m.copy();m.apply_scale(.001);sc.add_geometry(m,node_name=n,geom_name=n)
    sc.export(REPO+fn);print(fn,os.path.getsize(REPO+fn)//1024,'kB')
# ---- print files, turned for the printer, centred, on z=0
def place(m):m=m.copy();b=m.bounds;m.apply_translation((-(b[0,0]+b[1,0])/2,-(b[0,1]+b[1,1])/2,-b[0,2]));return m
for n in('grip_front_right','grip_front_left','grip_back_right','grip_back_left'):
    place(M[n]).export(G+n+'.stl')
c=place(M['clamp_r0']);cs=[T(c,((i%2)*26-13,(i//2)*16-8,0)) for i in range(4)];trimesh.util.concatenate(cs).export(G+'gimbal_clamp_x4.stl')
print('stl written',sorted(os.listdir(G)))
