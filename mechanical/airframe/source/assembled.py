import trimesh,numpy as np
from trimesh.transformations import rotation_matrix as R,translation_matrix as T
YB=-58;S=trimesh.Scene()
C=dict(grey=(178,185,194),dark=(38,40,46),black=(14,15,18),al=(205,202,192),pcb=(18,95,55),bat=(40,90,170),motor=(60,62,68),lens=(25,40,80),prop=(45,47,52),tube=(25,25,27))
def col(r):return trimesh.visual.material.PBRMaterial(baseColorFactor=[v/255 for v in r]+[1.],metallicFactor=.0,roughnessFactor=.55,doubleSided=True)
def add(n,m,c,X=None):
    m=m.copy()
    if X is not None:m.apply_transform(X)
    if len(m.faces)>40000:m=m.simplify_quadric_decimation(face_count=40000)
    m=trimesh.graph.smooth_shade(m,angle=np.radians(35));m.visual=trimesh.visual.TextureVisuals(material=col(C[c]))
    m.apply_transform(np.diag([.001,.001,.001,1]));m.apply_transform(R(-np.pi/2,[1,0,0]));S.add_geometry(m,node_name=n,geom_name=n)
L=trimesh.load
for n,c in(('upper_front','grey'),('upper_rear','grey'),('belly_front','dark'),('belly_rear','dark'),('visor','black'),('arm_front_right','dark'),('arm_front_left','dark'),('arm_rear_right','dark'),('arm_rear_left','dark')):add(n,L(f'asm_{n}.stl'),c)
add('heatsink',L('stl/heatsink_dummy.stl'),'al',T((0,YB,-12)))
add('lens',L('stl/lens_dummy.stl'),'lens',T((0,103.5,-4))@R(-np.pi/2,[1,0,0]))
B=lambda e,p:trimesh.creation.box(e).apply_translation(p)
add('motor_board',B((45.1,53.4,1.6),(0,YB,-11.2)),'pcb');add('flight_controller',B((45,45,1.6),(0,YB,.4)),'pcb');add('battery',B((43,75,43),(0,8,0)),'bat')
for i,(x,y,z,n) in enumerate([(101,78,17.5,'front_right'),(-101,78,17.5,'front_left'),(101,-62,7.5,'rear_right'),(-101,-62,7.5,'rear_left')]):
    add('motor_'+n,L('stl/motor_dummy_x4.stl'),'motor',T((x,y,z)));add('propeller_'+n,L(f'stl/propeller_dummy_{"AB"[i in(1,2)]}_x2.stl'),'prop',T((x,y,z+18.5)));add('pin_'+n,L('stl/pin_x4.stl'),'motor',T((x,y,z-18)))
for s,q in((1,'right'),(-1,'left')):
    for k,p,e in(('front',(28,46.6,5.2),(101,78,7.9)),('rear',(28,-39.8,-2.9),(101,-62,-2.1))):
        p=np.array(p)*(s,1,1);e=np.array(e)*(s,1,1);u=(e-p)/np.linalg.norm(e-p);add(f'tube_{k}_{q}',trimesh.creation.cylinder(8,segment=[p+u*.5,p+u*61],sections=48),'tube')
import os
D='/mnt/user-data/outputs/project-mayfly/mechanical/airframe/mayfly_assembled.glb';S.export(D);print(os.path.getsize(D)/1e6,(S.extents*1000).round(),len(S.geometry))
