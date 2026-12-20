import trimesh,numpy as np,vtk,collections,sys
for n in('upper_front','upper_rear','battery_hatch','belly_rear','clamp_front_right','arm_front_right','arm_rear_right','visor'):
    m=trimesh.load(f'asm_{n}.stl');p,f=trimesh.sample.sample_surface(m,25000,seed=1);nn=m.face_normals[f];d=-nn
    g=vtk.vtkSTLReader();g.SetFileName(f'asm_{n}.stl');g.Update();ob=vtk.vtkOBBTree();ob.SetDataSet(g.GetOutput());ob.BuildLocator();c=collections.Counter();A=m.area/25000
    for a,e in zip(p,d):
        q=vtk.vtkPoints();ids=vtk.vtkIdList();ob.IntersectWithLine(a+e*.01,a+e*3,q,ids)
        if q.GetNumberOfPoints():
            t=np.linalg.norm(np.array(q.GetPoint(0))-a);k=m.face_normals[ids.GetId(0)]
            if t<.8 and abs(np.dot(k,e))>.8:c[tuple((np.round(a/8)*8).astype(int))]+=1     # opposite faces nearly parallel = a real thin wall
    print(n,[(k,round(v*A,1)) for k,v in c.most_common(9) if v*A>4],'mm2')
