import trimesh,numpy as np,itertools,os
from trimesh.transformations import rotation_matrix as R,translation_matrix as T
YB=-59.5;ZMB=-14.;FCZ=-2.4
TB=(((28,46.6,5.2),(101,78,7.9)),((28,-39.8,-2.9),(101,-62,-2.1)))
MOT=[(101,78,17.5),(-101,78,17.5),(101,-62,7.5),(-101,-62,7.5)]
L=lambda f,X=np.eye(4):trimesh.load(f,force='mesh').apply_transform(X)
MIR=np.diag([-1.,1,1,1])
def tubeframe(k,s,h):      # local z along the tube, local x up
    p,q=[np.array(v,float)*(s,1,1) for v in TB[k]];u=(q-p)/np.linalg.norm(q-p);up=np.array([0,0,1.])-u[2]*u;up/=np.linalg.norm(up);X=np.eye(4);X[:3,0]=up;X[:3,2]=u;X[:3,1]=np.cross(u,up);X[:3,3]=p+u*h;return X
def parts(boards=True):
    P={n:L(f'asm_{n}.stl') for n in('upper_front','upper_rear','battery_hatch','belly_rear','visor','clamp_front_right','clamp_front_left','arm_front_right','arm_front_left','arm_rear_right','arm_rear_left')}
    P['heatsink']=L('stl/heatsink_dummy.stl',T((0,YB,ZMB))@R(np.pi,[0,0,1]))
    b=trimesh.creation.box((44.5,74,44.5));b.apply_translation((0,13.2,0));P['battery']=b
    for k,n in enumerate(('front','rear')):
        for s,q in((1,'right'),(-1,'left')):
            P[f'tube_{n}_{q}']=L(f'stl/tube_dummy_{n}_x2.stl',tubeframe(k,s,.2))
            for f,h0 in(('body',6.5),('motor',29)):
                m=L(f'stl/plug_{f}_end_x4.stl');m.apply_transform(R(np.pi/2,[0,1,0]))    # undo print turn
                m.apply_translation((0,0,-m.bounds[0][2]));e=m.bounds;m.apply_translation((-6.85-e[0][0],0,0));m.apply_transform(tubeframe(k,s,h0));P[f'plug_{f}_{n}_{q}']=m
    for i,(x,y,z) in enumerate(MOT):
        n=('front_right','front_left','rear_right','rear_left')[i];P['motor_'+n]=L('stl/motor_dummy_x4.stl',T((x,y,z)));P['propeller_'+n]=L(f'stl/propeller_dummy_{"AB"[i in(1,2)]}_x2.stl',T((x,y,z+18.7)))
    P['camera_plate']=L('stl/camera_plate.stl',T((0,94.5,-3))@R(np.pi/2,[1,0,0]))
    P['lens']=L('stl/lens_dummy.stl',T((0,105.5,-4))@R(-np.pi/2,[1,0,0]))
    c=trimesh.creation.box((25,1.2,24));c.apply_translation((0,97.2,-4));l_=trimesh.creation.box((8.6,5.5,8.6));l_.apply_translation((0,100.3,-4));c=trimesh.boolean.union([c,l_],engine='manifold');P['camera']=c
    P['video_board']=L('stl/video_board_dummy.stl',T((0,71,8)));P['gps_board']=L('stl/gps_board_dummy.stl',T((0,-89,11.5)))
    return P
def board(n):
    s=trimesh.load(f'/opt/res/pm/{n}.glb')
    M=np.eye(4)
    if n=='mb':M[:3,:3]=[[-1,0,0],[0,0,1],[0,1,0]];c=(122.5,0,124.15);o=(0,YB,ZMB)
    else:M[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]];c=(122.5,0,122.5);o=(0,YB,FCZ)
    X=T(o)@M@T(-np.array(c))@np.diag([1000,1000,1000,1]);s.apply_transform(X);return s
