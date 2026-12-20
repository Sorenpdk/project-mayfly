from asm import *
import vtk,collections
s=board('mb');H=L('stl/heatsink_dummy.stl',T((0,YB,ZMB))@R(np.pi,[0,0,1]));H.export('/tmp/h.stl')
g=vtk.vtkSTLReader();g.SetFileName('/tmp/h.stl');g.Update();ob=vtk.vtkOBBTree();ob.SetDataSet(g.GetOutput());ob.BuildLocator()
P=collections.defaultdict(list)
for k in s.graph.nodes_geometry:
    X,q=s.graph[k];v=trimesh.transform_points(s.geometry[q].vertices,X)
    if v[:,2].min()<ZMB-.2 and v[:,2].max()<ZMB+.3:P[k.split('_')[0]].append(v)
def up(x,y,z):
    q=vtk.vtkPoints();ob.IntersectWithLine((x,y,ZMB+.05),(x,y,-40),q,None);return q.GetPoint(0)[2] if q.GetNumberOfPoints() else None
rows=[]
for r,v in P.items():
    v=np.vstack(v);lo=v[:,2].min();x0,y0=v.min(0)[:2];x1,y1=v.max(0)[:2];t=[up(x,y,0) for x in np.linspace(x0+.2,x1-.2,5) for y in np.linspace(y0+.2,y1-.2,5)];t=[q for q in t if q is not None]
    rows.append((r,round(ZMB-lo,2),None if not t else round(lo-max(t),2),len(t)/25))
show=lambda f:[(r,h,g_,c) for r,h,g_,c in sorted(rows) if f(r)]
print('MOSFETs (height, smallest gap to metal, share covered)');print(show(lambda r:r[0]=='Q'))
print('processors, driver, converters',show(lambda r:r[0]=='U'));print('shunts',show(lambda r:r[0]=='R' and [h for q,h,_,_ in rows if q==r][0]>.5)[:14])
print('tightest of all:',sorted([(q[2],q[0],q[1]) for q in rows if q[2] is not None])[:12])
