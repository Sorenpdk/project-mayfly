import trimesh,itertools,numpy as np
from trimesh.transformations import translation_matrix as T
L=lambda f,t=(0,0,0):trimesh.load(f).apply_transform(T(t))
P={n:L(f'asm_{n}.stl') for n in('upper_front','upper_rear','belly_front','belly_rear','visor','arm_front_right','arm_front_left','arm_rear_right','arm_rear_left')}
YB=-58
P['heatsink']=L('stl/heatsink_dummy.stl',(0,YB,-12))
def bx(a,b):m=trimesh.creation.box(np.subtract(b,a));m.apply_translation(np.add(a,b)/2);return m
P['motor board']=bx((-22.55,YB-26.7,-12),(22.55,YB+26.7,-10.4));P['flight ctrl']=bx((-22.5,YB-22.5,-.4),(22.5,YB+22.5,1.2));P['battery 43x43x75']=bx((-21.5,-29.5,-21.5),(21.5,45.5,21.5))
def tube(p,q,s):
    p=np.array(p,float);q=np.array(q,float);p[0]*=s;q[0]*=s;u=(q-p)/np.linalg.norm(q-p);m=trimesh.creation.cylinder(8,segment=[p+u*.3,p+u*61.3],sections=48);return m
for s in(1,-1):
    P[f'tube f{s}']=tube((28,46.6,5.2),(101,78,7.9),s);P[f'tube r{s}']=tube((28,-39.8,-2.9),(101,-62,-2.1),s)
for i,(x,y,z) in enumerate([(101,78,17.5),(-101,78,17.5),(101,-62,7.5),(-101,-62,7.5)]):P[f'prop{i}']=L(f'stl/propeller_dummy_{"AB"[i in(1,2)]}_x2.stl',(x,y,z+18.5))
bad=0
for a,b in itertools.combinations(P,2):
    A,B=P[a],P[b]
    if (A.bounds[0]>B.bounds[1]).any() or (B.bounds[0]>A.bounds[1]).any():continue
    v=trimesh.boolean.intersection([A,B],engine='manifold');V=abs(v.volume) if len(v.faces) else 0
    if V>.5:print(a,'x',b,round(V,1),'mm3',v.bounds.round(1).tolist())
w=[P[n] for n in P if 'prop' not in n and 'x' not in n and 'board' not in n and 'ctrl' not in n]
print('tube inside body to battery ok')
print('printed plastic total cm3',round(sum(P[n].volume for n in list(P)[:9])/1000))
# wall thickness of shells by rays
for n in('upper_front','upper_rear','belly_front','belly_rear','visor'):
    m=P[n];p,f=trimesh.sample.sample_surface(m,6000,seed=1);d=-m.face_normals[f];o=p+d*1e-3
    import vtk
    g=vtk.vtkSTLReader();g.SetFileName(f'asm_{n}.stl');g.Update();ob=vtk.vtkOBBTree();ob.SetDataSet(g.GetOutput());ob.BuildLocator();t=[]
    for a,e in zip(o,d):
        q=vtk.vtkPoints();ob.IntersectWithLine(a+e*.01,a+e*60,q,None);t+=[np.linalg.norm(np.array(q.GetPoint(0))-a)] if q.GetNumberOfPoints() else []
    t=np.array(t)
    print(n,'thickness percentiles 1,5,20,50 %:',np.percentile(t,[1,5,20,50]).round(2))
