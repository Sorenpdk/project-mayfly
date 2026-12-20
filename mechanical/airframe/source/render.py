import re
src=open('p.py').read();src=src[:src.index("st=float(os")];exec(src)
def rd(f,c,T=None,op=1,mv=(0,0,0),cut=None):
    r=vtk.vtkSTLReader();r.SetFileName(f);r.Update();t=vtk.vtkTransform();t.Translate(*mv)
    if T:t.Translate(*T)
    q=vtk.vtkTransformPolyDataFilter();q.SetInputConnection(r.GetOutputPort());q.SetTransform(t);o=q
    if cut:
        pl=vtk.vtkPlane();pl.SetOrigin(*cut[0]);pl.SetNormal(*cut[1]);pc=vtk.vtkPlaneCollection();pc.AddItem(pl);k=vtk.vtkClipClosedSurface();k.SetInputConnection(q.GetOutputPort());k.SetClippingPlanes(pc);k.SetGenerateFaces(1);o=k
    n=vtk.vtkPolyDataNormals();n.SetInputConnection(o.GetOutputPort());n.SetFeatureAngle(35);return act(n,c,.3,op)
GRY=(.70,.725,.76);DK=(.135,.145,.165);OR=(.95,.54,.09);AL=(.82,.80,.74);GN=(.06,.36,.22);BK=(.06,.065,.08)
M=[(101,78,17.5),(-101,78,17.5),(101,-62,7.5),(-101,-62,7.5)]
def scene(e=0,cut=None,ins=False,parts=None):
    L=[]
    def a(f,c,T=None,mv=(0,0,0)):L.append(rd(f,c,T,1,tuple(e*k for k in mv),cut))
    a('asm_upper_front.stl',GRY,mv=(0,12,40));a('asm_upper_rear.stl',GRY,mv=(0,-12,40));a('asm_belly_front.stl',DK,mv=(0,12,-25));a('asm_belly_rear.stl',DK,mv=(0,-12,-25));a('asm_visor.stl',BK,mv=(0,45,10))
    for n,sx,sy in(('front_right',1,1),('front_left',-1,1),('rear_right',1,-1),('rear_left',-1,-1)):a(f'asm_arm_{n}.stl',DK,mv=(sx*45,sy*16,0))
    a('stl/heatsink_dummy.stl',AL,(0,YB,-12),mv=(0,-12,-55))
    if not e:
        for i,(x,y,z) in enumerate(M):
            a('stl/motor_dummy_x4.stl',(.2,.21,.23),(x,y,z));a(f'stl/propeller_dummy_{"AB"[i in(1,2)]}_x2.stl',(.13,.14,.16),(x,y,z+18.5))
    if ins:
        def c(cc,hh,col):
            q=vtk.vtkCubeSource();q.SetCenter(*cc);q.SetXLength(2*hh[0]);q.SetYLength(2*hh[1]);q.SetZLength(2*hh[2]);tf=vtk.vtkTriangleFilter();tf.SetInputConnection(q.GetOutputPort());tf.Update()
            w=vtk.vtkSTLWriter();w.SetFileName('/tmp/c.stl');w.SetInputConnection(tf.GetOutputPort());w.Write();L.append(rd('/tmp/c.stl',col,None,1,(0,0,0),cut))
        c((0,YB,-11.2),(22.5,26.7,.8),GN);c((0,YB,.4),(22.5,22.5,.8),GN);c((0,8,0),(21.5,37.5,21.5),(.16,.36,.66))
        for s in(-16.1,16.1):c((s,YB+4.1,-12.9),(2.5,12,.9),(.85,.35,.45));
    return L
if __name__=='__main__':
    c=(0,4,-2)
    shot(scene(),1500,900,(400,640,300),c,(0,0,1),25,'a1.png');shot(scene(),1000,700,(-380,-560,420),c,(0,0,1),27,'a2.png');shot(scene(),1000,700,(300,-420,-420),c,(0,0,1),27,'a3.png')
    shot(scene(1),1500,1000,(420,560,330),(0,0,0),(0,0,1),33,'a4.png')
    shot(scene(0,((0,YB-16,0),(0,1,0)),True),1200,700,(0,-600,0),(0,YB,-2),(0,0,1),11,'a5.png')
    shot(scene(0,((0,0,0),(-1,0,0)),True),1500,600,(700,0,0),(0,0,-3),(0,0,1),14,'a6.png')
