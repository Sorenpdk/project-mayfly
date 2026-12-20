import numpy as np,vtk,sys
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from PIL import Image
S=.8
xs=np.arange(-60,60.1,S,dtype=np.float32);ys=np.arange(-165,120,S,dtype=np.float32);zs=np.arange(-62,62,S,dtype=np.float32)
Z,Y,X=np.meshgrid(zs,ys,xs,indexing='ij');AX=np.abs(X)
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def ss(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def box(c,h,r,y=None):
    q=[np.abs(p-cc)-hh+r for p,cc,hh in zip((X,Y,Z),c,h)]
    return np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)+np.sqrt(sum(np.maximum(a,0)**2 for a in q))-r
def cap(a,b,ra,rb=None,m=True):
    rb=ra if rb is None else rb;a=np.array(a,float);ba=np.array(b,float)-a;px=(AX if m else X)-a[0]
    h=np.clip((px*ba[0]+(Y-a[1])*ba[1]+(Z-a[2])*ba[2])/(ba@ba),0,1)
    return np.sqrt((px-ba[0]*h)**2+(Y-a[1]-ba[1]*h)**2+(Z-a[2]-ba[2]*h)**2)-(ra+(rb-ra)*h)
def ell(c,r,m=False):
    k=np.sqrt((((AX if m else X)-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2);return (k-1)*min(r)
def loft(st,p=2.8):  # stations: y, halfwidth, z centre, half height
    st=np.array(sorted(st),float);from scipy.interpolate import PchipInterpolator as I
    y=np.clip(Y[0,:,0],st[0,0],st[-1,0]);w,zc,h=[np.maximum(I(st[:,0],st[:,i])(y),.5 if i!=2 else -99)[None,:,None].astype(np.float32) for i in(1,2,3)]
    k=((AX/w)**p+(np.abs(Z-zc)/h)**p)**(1/p);d=(k-1)*np.minimum(w,h)
    return np.maximum(d,np.maximum(st[0,0]-Y,Y-st[-1,0]))
def mesh(d):
    im=vtk.vtkImageData();im.SetDimensions(len(xs),len(ys),len(zs));im.SetSpacing(S,S,S);im.SetOrigin(float(xs[0]),float(ys[0]),float(zs[0]));im.GetPointData().SetScalars(numpy_to_vtk(d.astype(np.float32).ravel(),deep=True))
    f=vtk.vtkFlyingEdges3D();f.SetInputData(im);f.SetValue(0,0);f.ComputeNormalsOff();s=vtk.vtkWindowedSincPolyDataFilter();s.SetInputConnection(f.GetOutputPort());s.SetNumberOfIterations(20);s.SetPassBand(.1);s.NormalizeCoordinatesOn()
    n=vtk.vtkPolyDataNormals();n.SetInputConnection(s.GetOutputPort());n.SetFeatureAngle(50);n.Update();return n.GetOutput()
def act(src,c,spec=.3,op=1,T=None):
    m=vtk.vtkPolyDataMapper();m.SetInputData(src) if isinstance(src,vtk.vtkPolyData) else m.SetInputConnection(src.GetOutputPort());m.ScalarVisibilityOff();a=vtk.vtkActor();a.SetMapper(m);p=a.GetProperty();p.SetColor(*c);p.SetSpecular(spec);p.SetSpecularPower(30);p.SetAmbient(.2);p.SetDiffuse(.85);p.SetOpacity(op)
    if T:a.SetUserTransform(T)
    return a
def tube(pts,r,c,op=1,spec=.3):
    P=vtk.vtkPoints();[P.InsertNextPoint(*p) for p in pts];sp=vtk.vtkParametricSpline();sp.SetPoints(P);f=vtk.vtkParametricFunctionSource();f.SetParametricFunction(sp);f.SetUResolution(60)
    t=vtk.vtkTubeFilter();t.SetInputConnection(f.GetOutputPort());t.SetRadius(r);t.SetNumberOfSides(28);t.CappingOn();return act(t,c,spec,op)
def ring(x,y,z,R,r,c,op=1):return tube([(x+R*np.cos(a),y+R*np.sin(a),z) for a in np.linspace(0,2*np.pi,49)],r,c,op)
def cyl(x,y,z0,z1,r,c,op=1,b=.8):
    b=min(b,(z1-z0)/2);pts=[(0,z0),(r-b,z0),(r,z0+b),(r,z1-b),(r-b,z1),(0,z1)];P=vtk.vtkPoints();L=vtk.vtkCellArray();L.InsertNextCell(6)
    for i,(q,w) in enumerate(pts):P.InsertNextPoint(q,0,w);L.InsertCellPoint(i)
    pd=vtk.vtkPolyData();pd.SetPoints(P);pd.SetLines(L);e=vtk.vtkRotationalExtrusionFilter();e.SetInputData(pd);e.SetResolution(56);n=vtk.vtkPolyDataNormals();n.SetInputConnection(e.GetOutputPort());n.SetFeatureAngle(35);T=vtk.vtkTransform();T.Translate(x,y,0);return act(n,c,.4,op,T)
def cube(c,h,col,op=1):
    q=vtk.vtkCubeSource();q.SetCenter(*c);q.SetXLength(2*h[0]);q.SetYLength(2*h[1]);q.SetZLength(2*h[2]);return act(q,col,.3,op)
def prop(x,y,z,d,col,ph):
    out=[]
    for k in range(3):
        P=vtk.vtkPoints();C=vtk.vtkCellArray();n=26
        for i in range(n):
            t=i/(n-1);r=6+57.5*t;ch=(5+9*np.sin(np.pi*min(1,t*.95+.12))**.8)*(1-.75*t**6);tw=np.radians(34-24*t);a=ph+k*2*np.pi/3-.22*d*t*t
            for s in(-.35,-.05,.3,.65):
                u=s*ch*d;w=-s*ch*np.sin(tw)+.06*ch*(1-(2*(s-.15))**2);u*=np.cos(tw)
                P.InsertNextPoint(x+r*np.cos(a)-u*np.sin(a),y+r*np.sin(a)+u*np.cos(a),z+w)
        for i in range(n-1):
            for j in range(3):
                q=vtk.vtkQuad();[q.GetPointIds().SetId(m,v) for m,v in enumerate((i*4+j,i*4+4+j,i*4+5+j,i*4+1+j))];C.InsertNextCell(q)
        pd=vtk.vtkPolyData();pd.SetPoints(P);pd.SetPolys(C);nn=vtk.vtkPolyDataNormals();nn.SetInputData(pd);nn.SetFeatureAngle(80);out.append(act(nn,col,.3,.93))
    dk=vtk.vtkDiskSource();dk.SetInnerRadius(8);dk.SetOuterRadius(63.5);dk.SetCircumferentialResolution(90);T=vtk.vtkTransform();T.Translate(x,y,z);out.append(act(dk,col,0,.10,T));out.append(cyl(x,y,z-3,z+5,6,(.12,.12,.14)));return out
K=(.13,.14,.17);CF=(.10,.105,.12);G=(.66,.69,.73);AM=(.95,.56,.10);TL=(.10,.36,.40);BL=(.16,.36,.66)
def motors(M,zb,col,leg=None):
    o=[]
    for i,(x,y) in enumerate(M):
        o+=[cyl(x,y,zb-9,zb+2,15.5,col),cyl(x,y,zb+2,zb+16,13.8,(.22,.23,.26)),cyl(x,y,zb+6,zb+9,14.0,AM,1,.3)]+prop(x,y,zb+21,1 if i in(0,3) else -1,(.17,.18,.21),i*.7+.3)
        if leg:o+=[tube([(x,y,zb-6),(x,y,leg)],4,col),cyl(x,y,leg-3,leg,6.5,K)]
    return o
def lens(y,z,r=9):
    o=[]
    for R,l,c in((r+2.5,0,(.05,.05,.06)),(r,3,(.10,.10,.12)),(r*.62,4,(.12,.17,.30))):
        a=cyl(0,0,0,6+l,R,c);T=vtk.vtkTransform();T.Translate(0,y,z);T.RotateX(-90);a.SetUserTransform(T);o.append(a)
    return o
def gps(y,z):return [cube((0,y,z),(12.5,12.5,3.5),(.82,.83,.80)),cube((0,y,z+3.6),(9,9,.6),(.70,.62,.42))]
def ant(x,y,z0,h,t=0):return [tube([(x,y,z0),(x,y-t*.5,z0+h*.5),(x,y-t,z0+h)],1.6,K),tube([(x,y-t*.6,z0+h*.62),(x,y-t,z0+h)],3.0,K)]
def grooves(d,f,w=.7,dep=1.0):return np.maximum(d,-np.maximum(np.abs(f)-w,-(d+dep)))
def A():
    M=[(102,67.5),(-102,67.5),(102,-67.5),(-102,-67.5)]
    d=loft([(98,19,2,16),(88,27,1,21),(60,33,0,25),(0,35,0,27),(-60,33,0,26),(-88,25,1,20),(-96,16,2,14)],3.4)
    d=smin(d,cap((26,58,6),(47,61,6),10,8),10);d=smin(d,cap((26,-58,0),(47,-61,0),11,8),10)
    d=grooves(d,Z-8+0*X);d=np.maximum(d,-np.maximum(np.maximum(np.abs(((Y+36)/6)%1-.5)*6-1.1,np.abs(Y+36)-17),np.maximum(np.abs(Z+4)-9,-(d+1.5))))
    top=np.maximum(d-.6,np.maximum(13-Z,AX-24));top=smax(top,np.abs(Y+10)-62,4)
    L=[act(mesh(d),G),act(mesh(top),K)]
    for (x,y),z in zip(M,(6,6,0,0)):L.append(tube([(np.sign(x)*38,np.sign(y)*60,z),(x,y,z+(0))],6,CF))
    L+=motors(M[:2],11,G,-42)+motors(M[2:],5,G,-42)+lens(93,2)+gps(-48,31)+ant(-20,-80,15,55)+ant(20,-80,15,55)
    return L,(0,0,0)
def Bo():
    q=79.5;M=[(q,q),(-q,q),(q,-q),(-q,-q)];L=[]
    for z in(0,-12):L.append(act(mesh(smin(box((0,0,z),(27,62,1.2),1),box((0,0,z),(34,34,1.2),1),6)),CF))
    for x,y in M:L.append(tube([(np.sign(x)*8,np.sign(y)*8,-6),(x,y,-6)],6,CF));L.append(tube([(np.sign(x)*20,np.sign(y)*20,-6),(np.sign(x)*33,np.sign(y)*33,-6)],8.5,AM))
    for x in(-22,22):
        for y in(-55,55):L.append(cyl(x,y,-11,0,3,AM))
    L+=motors(M,-1,AM,-64)
    for z,c in((6,(.1,.36,.22)),(15,(.1,.36,.22))):L.append(cube((0,0,z),(22.5,22.5,.8),c))
    for x in(-15.25,15.25):
        for y in(-15.25,15.25):L.append(cyl(x,y,0,20,2.2,(.75,.76,.8)))
    L+=[cube((0,0,9),(6,6,1.5),K),cube((0,2,18),(7,7,1.2),K),cube((0,0,-35),(21.5,37.5,21.5),BL)]
    for y in(-18,18):L.append(act(mesh(np.maximum(box((0,y,-24),(23.2,5,34),3),-box((0,y,-24),(21.8,9,32.6),2))),K))
    L.append(act(mesh(box((0,68,-6),(13,9,13),3)),AM));L+=lens(74,-6)+[tube([(0,-56,0),(0,-64,34)],3.2,AM)]+gps(-64,38)+ant(-20,-60,0,55)+ant(20,-60,0,55)
    return L,(0,0,-8)
def Cc():
    M=[(104,72),(-104,72),(104,-64),(-104,-64)]
    d=loft([(100,9,-3,9),(93,20,-2,17),(78,27,0,22),(45,36,0,31),(5,36.5,0,31.5),(-32,35,1,30),(-72,19,6,16),(-105,11,12,9.5),(-140,6,20,5.5),(-150,3,23,2.5)],2.2)
    d=smin(d,ell((19,82,7),(12,15,13),True),5)
    d=smin(d,cap((22,42,12),(48,56,17),10,7),12);d=smin(d,cap((20,-30,8),(48,-46,13),10,7),12)
    ab=np.maximum(d,0)*0+d
    for y in(-48,-62,-76,-90,-104,-118,-131):ab=np.maximum(ab,-np.maximum(np.abs(Y-y+.25*Z)-1.0,-(d+1.3)))
    eyes=ell((19,82,7),(12.7,15.7,13.7),True);eyes=np.maximum(eyes,-(AX-14))
    back=np.maximum(d-.7,np.maximum(16-Z,np.abs(Y-12)-34));back=smax(back,AX-19,3)
    L=[act(mesh(ab),TL),act(mesh(eyes),(.07,.08,.10),.8),act(mesh(back),AM)]
    for (x,y) in M:
        s=np.sign(x);f=y>0;a=(s*40,52 if f else -41,16 if f else 12);L.append(tube([a,(s*70,(a[1]+y)/2,a[2]+3),(x,y,15)],6,CF))
    L+=motors(M,20,TL,-40)+lens(93,-3,8)+gps(-112,24)
    L+=[tube([(-4,-142,21),(-20,-168,34),(-26,-180,72)],1.7,K),tube([(4,-142,21),(20,-168,34),(26,-180,72)],1.7,K),tube([(-24.5,-177,55),(-26,-180,74)],3,AM),tube([(24.5,-177,55),(26,-180,74)],3,AM)]
    return L,(0,-15,4)
def Dd():
    q=82;M=[(q,q),(-q,q),(q,-q),(-q,-q)]
    d=loft([(88,14,-12,13),(76,22,-13,18),(40,33,-17,30),(0,33.5,-17,30.5),(-40,33,-17,30),(-76,20,-12,17),(-86,12,-11,12)],3.2)
    d=smin(d,cap((14,22,0),(44,48,0),11,8),9);d=smin(d,cap((14,-22,0),(44,-48,0),11,8),9);d=grooves(d,Z+12)
    L=[act(mesh(d),G),act(mesh(box((0,0,13),(18,30,3),3)),K)]
    for i,(x,y) in enumerate(M):
        sx,sy=np.sign(x),np.sign(y);L.append(tube([(sx*38,sy*42,0),(x,y,0)],6,CF))
        for z in(14,30):L.append(ring(x,y,z,70,2.6,AM))
        for a in np.arange(0,360,45)+22.5:
            c,s=np.cos(np.radians(a)),np.sin(np.radians(a));L.append(tube([(x+70*c,y+70*s,14),(x+70*c,y+70*s,30)],1.8,AM))
        for a in(45,165,285):
            b=np.arctan2(y,x)+np.radians(a-45);L.append(tube([(x+13*np.cos(b),y+13*np.sin(b),-1),(x+70*np.cos(b),y+70*np.sin(b),14)],2.6,AM))
    L+=motors(M,5,G,-46)+lens(82,-12)+[tube([(0,-70,0),(0,-78,38)],3.2,K)]+gps(-78,42)+ant(-12,-82,-2,62)+ant(12,-82,-2,62)
    return L,(0,0,0)
def shot(L,w,h,pos,foc,up,va,fn):
    r=vtk.vtkRenderer();r.SetBackground(.955,.96,.97);[r.AddActor(a) for a in L];k=vtk.vtkLightKit();k.SetKeyLightIntensity(.9);k.AddLightsToRenderer(r);r.SetUseDepthPeeling(1);r.SetMaximumNumberOfPeels(12)
    W=vtk.vtkRenderWindow();W.SetOffScreenRendering(1);W.SetAlphaBitPlanes(1);W.SetMultiSamples(0);W.SetSize(w*2,h*2);W.AddRenderer(r);c=r.GetActiveCamera();c.SetFocalPoint(*foc);c.SetPosition(*[p+f for p,f in zip(pos,foc)]);c.SetViewUp(*up);c.SetViewAngle(va);r.ResetCameraClippingRange();W.Render()
    f=vtk.vtkWindowToImageFilter();f.SetInput(W);f.ReadFrontBufferOff();f.Update();o=f.GetOutput();a=vtk_to_numpy(o.GetPointData().GetScalars()).reshape(h*2,w*2,-1)[::-1,:,:3];W.RemoveRenderer(r);Image.fromarray(a.copy()).resize((w,h),Image.LANCZOS).save(fn)
def fit(n,w,h,p,y0,y1):
    pass
for n,f in(('A',A),('B',Bo),('C',Cc),('D',Dd)):
    if len(sys.argv)>1 and n not in sys.argv[1]:continue
    L,c=f();shot(L,860,640,(430,620,400),c,(0,0,1),28 if n!='C' else 30,f'/tmp/d{n}1.png');shot(L,420,420,(0,-1,900),c,(0,1,0),24 if n!='C' else 25,f'/tmp/d{n}2.png');shot(L,420,300,(900,0,60),c,(0,0,1),22,f'/tmp/d{n}3.png')
