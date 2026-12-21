import pickle,numpy as np,trimesh,manifold3d as m3,itertools,glob
from grip import box,cyl,GX,GY,FL,FZ,BODY,SP,TX,TY,VIB
MF=m3.Manifold
R=pickle.load(open('grips.pkl','rb'));M=R['M'];LS=R['LS']
def mf(m):me=m3.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32));me.merge();o=MF(me);assert o.status()==m3.Error.NoError,o.status();return o
P={k:mf(v) for k,v in M.items()}
for f in('centre_front','centre_back','battery_door'):P['cb_'+f]=mf(trimesh.load(f'cb_{f}.stl'))
# gimbal placeholders and switch, both sides
def gimbal(s):
    g=box(GX-FL[0],GX+FL[0],GY-FL[1],GY+FL[1],FZ[0],FZ[1])+box(GX-BODY,GX+BODY,GY-BODY,GY+BODY,-30.5,FZ[0])+cyl(GX,GY,FZ[1],2,15.5)  # 15.5 mm ball/boot above the flange
    return g if s>0 else g.mirror((1,0,0))
P['gimbal_r']=gimbal(1);P['gimbal_l']=gimbal(-1)
P['switch']=cyl(TX,TY,-14,8,3.0)+box(TX-6.4,TX+6.4,TY-3.5,TY+3.5,-14,-4.6)   # 12.8 x 7 body, panel at the front
P['vibmotor']=cyl(*VIB,R['VIBZ']+.05,R['VIBZ']+2.75,5.0)
def zs(o):return o
bad=0
names=list(P)
for a,b in itertools.combinations(names,2):
    if a[:4]==b[:4]=='clam':continue
    v=(P[a]^P[b]).volume()
    if v>0.01:
        bb=(P[a]^P[b]).bounding_box();print('OVERLAP',a,b,round(v,3),'mm3',np.round(bb,1));bad+=1
print('overlap pairs:',bad)
# clearances that matter
def dist(a,b):return P[a].min_gap(P[b],5)
for a,b in(('grip_front_right','cb_centre_front'),('grip_back_right','cb_centre_back'),('grip_front_right','cb_centre_back'),('grip_back_right','cb_centre_front'),('grip_front_right','grip_back_right'),('grip_front_right','gimbal_r'),('grip_back_right','gimbal_r'),('clamp_r0','gimbal_r'),('clamp_r0','grip_front_right'),('clamp_r1','gimbal_r'),('switch','grip_front_right'),('vibmotor','grip_back_right'),('switch','gimbal_r')):
    print(f'gap {a:18s} {b:18s} {dist(a,b):.2f} mm')
# the checks must fire: move the right grip 0.5 mm toward the box
g=P['grip_front_right'].translate((-.5,0,0));print('moved grip overlaps box front:',round((g^P['cb_centre_front']).volume(),2),'mm3')
