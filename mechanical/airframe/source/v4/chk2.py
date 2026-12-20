from asm import *
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
P=parts();skip=lambda a,b:a.startswith('plug') and b.startswith('tube') or a.startswith('tube') and b.startswith('plug')
for a,b in itertools.combinations(P,2):
    A,B=P[a],P[b]
    if (A.bounds[0]>B.bounds[1]).any() or (B.bounds[0]>A.bounds[1]).any():continue
    v=trimesh.boolean.intersection([A,B],engine='manifold')
    if len(v.faces) and abs(v.volume)>1:print('OVERLAP',a,b,round(abs(v.volume),1),v.bounds.round(1).tolist())
def inside(m,pts):
    r=vtk.vtkPolyData();q=vtk.vtkPoints();q.SetData(numpy_to_vtk(pts.astype(float),deep=True));r.SetPoints(q)
    f='/tmp/i.stl';m.export(f);g=vtk.vtkSTLReader();g.SetFileName(f);e=vtk.vtkSelectEnclosedPoints();e.SetInputData(r);e.SetSurfaceConnection(g.GetOutputPort());e.SetTolerance(1e-7);e.Update();return vtk_to_numpy(e.GetOutput().GetPointData().GetArray('SelectedPoints')).astype(bool)
BD={}
for n in('mb','fc'):
    s=board(n);m=trimesh.util.concatenate([trimesh.Trimesh(trimesh.transform_points(s.geometry[s.graph[k][1]].vertices,s.graph[k][0]),s.geometry[s.graph[k][1]].faces,process=False) for k in s.graph.nodes_geometry])
    p=m.vertices;i=np.random.default_rng(0);BD[n]=p;print(n,'bounds',p.min(0).round(1),p.max(0).round(1))
    q=np.vstack([p[::3],trimesh.sample.sample_surface(m,60000,seed=2)[0]])
    for o in('upper_front','upper_rear','battery_hatch','belly_rear','heatsink','battery','tube_rear_right','tube_rear_left'):
        h=inside(P[o],q)
        if h.any():print('  board',n,'inside',o,h.sum(),q[h].min(0).round(1),q[h].max(0).round(1))
# distance between boards and plate
print('gap top of motor board parts to flight controller parts',round(BD['fc'][:,2].min()-BD['mb'][:,2].max(),1))
# every screw path must be open from outside to the insert (ray along the axis)
def path(name,ms,p0,p1,r=1.3):
    p0,p1=np.array(p0,float),np.array(p1,float);hit=[]
    for m in ms:
        for a in range(8):
            o=np.array([np.cos(a*np.pi/4),np.sin(a*np.pi/4),0])*r;d=(p1-p0)/np.linalg.norm(p1-p0)
            if abs(d[2])<.5:o=o[[0,2,1]]
            t=np.linspace(0,1,60)[:,None];h=inside(P[m],p0+o+(p1-p0)*t)
            if h.any():hit.append(m);break
    print(f'  {name:34s}','clear' if not hit else f'BLOCKED by {hit}')
U=lambda k:(lambda p,q:((q-p)/np.linalg.norm(q-p)))(*[np.array(v,float) for v in TB[k]])
for k,n in enumerate(('front','rear')):
    u=U(k);p=np.array(TB[k][0],float);nn=np.array([-u[1],u[0],0])/np.hypot(u[0],u[1])
    bot='clamp_front_right' if k==0 else 'belly_rear';up='upper_'+n
    for s in(-1,1):
        c=p+u*13+nn*11.7*s;path(f'{n} clamp bolt {s}',[bot,up,'battery_hatch'],c-(0,0,30),c+(0,0,5.5))
    c=p+u*13;path(f'{n} tube bolt at the body',[bot,'battery_hatch'],c-(0,0,30),c-(0,0,8.2))
    for h in(35,49):c=p+u*h;path(f'{n} tube bolt {h}',[f'arm_{n}_right'],c-(0,0,30),c-(0,0,8.4))
    x,y,z=MOT[2*k]
    for a in(-8,8):
        for b in(-8,8):path(f'{n} motor screw {a},{b}',[f'arm_{n}_right'],(x+a,y+b,-38),(x+a,y+b,z+1))
for x,y in((30.9,-22.2),(27.4,74.0),(22.1,-92.2)):path(f'cover screw {x},{y}',['battery_hatch','belly_rear','upper_front','upper_rear','clamp_front_right','heatsink'],(x,y,-34),(x,y,-7.5+.035*(y+20)+5.5))
path('joint bolt',['upper_front','upper_rear'],(28.7,-3,-2.6),(28.7,-18,-2.6))
for y in(-41,-76):path(f'heatsink screw {y}',['belly_rear'],(27.4,y,-34),(27.4,y,-19.6))

# does every screw hold what it should: plastic all round under the head in part A, and all round the insert in part B
def ring(m,x,y,z,r):
    a=np.linspace(0,2*np.pi,24,endpoint=False);return inside(P[m],np.c_[x+r*np.cos(a),y+r*np.sin(a),np.full(24,z)]).mean()
def holds(n,A,zA,B,zB,x,y):
    a=ring(A,x,y,zA,2.4);b=min(ring(B,x,y,q,2.75) for q in zB) if B else 1;print(f"  HOLD {n:28s} head on {A} {a:4.0%}, insert in {B} {b:4.0%}","" if a>.95 and b>.95 else "  <<< BAD")
for k,n in enumerate(('front','rear')):
    u=U(k);p=np.array(TB[k][0],float);nn=np.array([-u[1],u[0],0])/np.hypot(u[0],u[1]);bot='clamp_front_right' if k==0 else 'belly_rear'
    for s_ in(-1,1):
        c=p+u*13+nn*11.7*s_;holds(f'{n} clamp {s_}',bot,c[2]-3,'upper_'+n,(c[2]+1,c[2]+3,c[2]+5),c[0],c[1])
    c=p+u*13;holds(f'{n} tube screw body',bot,c[2]-10,None,0,c[0],c[1])
    for h in(35,49):c=p+u*h;holds(f'{n} tube screw arm {h}',f'arm_{n}_right',c[2]-9.6,None,0,c[0],c[1])
    x,y,z=MOT[2*k]
    for a in(-8,8):
        for b in(-8,8):holds(f'{n} motor {a},{b}',f'arm_{n}_right',z-2,None,0,x+a,y+b)
for x,y,A,B,d in((30.9,-22.2,'battery_hatch','upper_rear',2.5),(27.4,74.0,'battery_hatch','upper_front',2.5),(22.1,-92.2,'belly_rear','upper_rear',1.5)):
    z=-7.5+.035*(y+20);holds(f'cover {x},{y}',A,z-d,B,(z+1,z+3,z+5),x,y)
for y in(-41,-76):holds(f'heatsink {y}','belly_rear',-20.5,None,0,27.4,y)
rho=dict(petg=1.27)
fr=[n for n in P if n.startswith(('upper','battery_hatch','belly','visor','clamp','arm'))]
g=sum(P[n].volume for n in fr)/1000*1.27
for nm,(x0,x1,y0,y1,z0,z1) in dict(video_space=(-20,20,55.5,86.5,2,14),gps_space=(-11,11,-102,-76,7.5,17.6)).items():
    b=trimesh.creation.box((x1-x0,y1-y0,z1-z0));b.apply_translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
    for k in P:
        if k in('video_board','gps_board'):continue
        v=trimesh.boolean.intersection([b,P[k]],engine='manifold')
        if len(v.faces) and abs(v.volume)>1:print('OVERLAP',nm,k,round(abs(v.volume),1),v.bounds.round(1).tolist())
for pts,up in(((19,57,9.6),'upper_front'),((19,85,9.6),'upper_front'),((12.5,-101.5,13.1),'upper_rear'),((12.5,-76.5,13.1),'upper_rear')):
    x,y,z=pts;print(f'  HOLD post {x},{y}',f"{min(ring(up,x,y,z+q,2.2) for q in(.5,2,3.5)):.0%}")
print('printed frame if solid',round(g),'g')
for n in('upper_front','upper_rear','battery_hatch','belly_rear','arm_front_right','clamp_front_right','visor'):
    m=P[n];p,f=trimesh.sample.sample_surface(m,5000,seed=1);d=-m.face_normals[f];m.export('/tmp/t.stl');g_=vtk.vtkSTLReader();g_.SetFileName('/tmp/t.stl');g_.Update();ob=vtk.vtkOBBTree();ob.SetDataSet(g_.GetOutput());ob.BuildLocator();t=[]
    for a,e in zip(p,d):
        q=vtk.vtkPoints();ob.IntersectWithLine(a+e*.01,a+e*60,q,None)
        if q.GetNumberOfPoints():t.append(np.linalg.norm(np.array(q.GetPoint(0))-a))
    print(n,'wall 1,5,50 %',np.percentile(t,[1,5,50]).round(2))
