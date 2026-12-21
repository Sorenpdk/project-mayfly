"""Gamepad grips, version 4: smooth skins from the shell-v3 shape, every hole, post and joint cut exactly (manifold3d).
Right grip is built, the left one is its mirror (the arm switch and the vibration motor are on the right only)."""
import numpy as np,vtk,os,sys,trimesh
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
import manifold3d as m3
from scipy.interpolate import splprep,splev
from scipy.ndimage import distance_transform_edt,gaussian_filter,map_coordinates
from matplotlib.path import Path
MF=m3.Manifold
S=float(os.environ.get('S','.35'))
xs=np.arange(44,113.01,S,dtype=np.float32);ys=np.arange(-84,66.01,S,dtype=np.float32);zs=np.arange(-50,6.01,S,dtype=np.float32)
Z,Y,AX=np.meshgrid(zs,ys,xs,indexing='ij')
SX=52.7;GAP=.5;D=-38.;W=2.4;SP=-17.
GX,GY=75.,8.;TX,TY=76.,48.5
def rmax(a,b,r):return np.minimum(np.maximum(a,b),-r)+np.hypot(np.maximum(a+r,0),np.maximum(b+r,0))
def ss(t):t=np.clip(t,0,1);return t*t*(3-2*t)
# ---------------- shape (same formulas as shell v3)
pts=[(30,46.5),(46,46.5),(57,47.2),(66,53.5),(76,58.5),(89,57),(98.5,47),(101.5,30),(101.5,10),(101,-10),(103,-30),(106,-50),(105,-65),(98,-74),(87,-76.5),(75,-73.8),(65.5,-67),(58,-57),(53,-45),(48,-34),(38,-26),(30,-20)]
p=np.array(pts+[pts[0]],float).T;tck,_=splprep(p[:,:-1],s=0,k=3);c=np.array(splev(np.linspace(0,1,1400),tck)).T
h=.1;gx=np.arange(0,118,h);gy=np.arange(-90,70,h);GXm,GYm=np.meshgrid(gx,gy)
ins=Path(np.vstack([[20,46.5],c,[20,-46.5]])).contains_points(np.c_[GXm.ravel(),GYm.ravel()]).reshape(GXm.shape)|((GXm<60)&(GXm>15)&(np.abs(GYm)<46.5)&(GYm<40))
sd=(distance_transform_edt(~ins)-distance_transform_edt(ins))*h;sd=gaussian_filter(sd,6)
o2=map_coordinates(sd,[(Y[0].ravel()-gy[0])/h,(AX[0].ravel()-gx[0])/h],order=1,mode='nearest').reshape(Y[0].shape).astype(np.float32)
o2=np.broadcast_to(o2,AX.shape)
t=ss((AX-55)/22);low=ss((-Y-22)/50)
zf=Z+4.5*low*t
zb=-(Z-(D-5*ss((-Y-5)/45)*t+3*ss((-Y-45)/32)*t+5*ss((Y-20)/35)*t))
def gfield(off=0.):
    """grip shape grown inward by off (off>0: smaller), without the cut at the centre box"""
    return rmax(rmax(o2+off,zf+off,np.maximum(5+7*t*low-off,.6)),zb+off,np.maximum(8+9*t-off,.6))
J=SX+GAP                                   # joint face, 0.5 mm from the centre box wall at 52.7+0.2
outer=rmax(gfield(),J-AX,1.2)
def inner(off):return np.maximum(gfield(W+off),J-1-AX)   # open toward the centre box
def skin(d):
    d=d.astype(np.float32).copy();d=np.where(np.abs(d)<1e-4,np.float32(1e-4),d)
    for ax in range(3):
        e=np.moveaxis(d,ax,0);e[0]=np.maximum(e[0],.05);e[-1]=np.maximum(e[-1],.05)
    im=vtk.vtkImageData();im.SetDimensions(len(xs),len(ys),len(zs));im.SetSpacing(S,S,S);im.SetOrigin(float(xs[0]),float(ys[0]),float(zs[0]))
    im.GetPointData().SetScalars(numpy_to_vtk(np.clip(d,-5,5).ravel(),deep=True))
    f=vtk.vtkFlyingEdges3D();f.SetInputData(im);f.SetValue(0,0);f.ComputeNormalsOff();f.Update();q=f.GetOutput()
    v=vtk_to_numpy(q.GetPoints().GetData()).astype(np.float32);tr=vtk_to_numpy(q.GetPolys().GetData()).reshape(-1,4)[:,1:].astype(np.uint32)
    for tt in(tr,tr[:,::-1]):
        me=m3.Mesh(vert_properties=v,tri_verts=tt.copy());me.merge();o=MF(me)
        if o.status()==m3.Error.NoError and o.volume()>0:break
    assert o.status()==m3.Error.NoError,o.status()
    return max(o.decompose(),key=lambda q:q.volume()).simplify(.01)
def zsurf(d,x,y,top):
    """height where field d crosses zero at (x,y): top=True for the front skin"""
    i=int(round((x-xs[0])/S));j=int(round((y-ys[0])/S));col=d[:,j,i];k=np.where(col<0)[0];k=k[-1] if top else k[0]
    a,b=(col[k],col[k+1]) if top else (col[k-1],col[k]);z0=zs[k] if top else zs[k-1]
    return float(z0+S*a/(a-b))
# ---------------- exact helpers
def box(x0,x1,y0,y1,z0,z1):return MF.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def cyl(x,y,z0,z1,r,r2=None,n=72):return MF.cylinder(z1-z0,r,r if r2 is None else r2,n).translate((x,y,z0))
def U(*a):
    r=a[0]
    for q in a[1:]:r=r+q
    return r
# lugs on the centre back (from box.py): x 47..63.6, z -33..-17.1, M3 insert from below at (58.5, y)
LUGS=[((36.5,44.1),40.3),((-35.5,-26.5),-31.)]
LUGCUT=U(*[box(46,64.1,y0-.35,y1+.35,-33.35,-16.5) for (y0,y1),_ in LUGS])
# gimbal placeholder: RadioMaster AG01 Mini, 49 x 42 x 48 mm. Flange 42 x 49 x 3 under the front, body 38 x 38
FL=(21.,24.5);FZ=(-5.5,-2.5);BODY=19.
CLAMP=[(GX,GY+28.8),(GX,GY-28.8)]          # M3 inserts for the two clamp bars per grip
JOINT=[(95.,40.5),(96.5,-62.),(63.5,-21.)]  # front and back screwed together, M3 socket head from the back
JL=[16,20,20]                              # screw lengths: all tips end 6 mm above the split, in the insert
VIB=(88.,-49.)                            # coin vibration motor 10 x 2.7 mm, right grip only
def build():
    print('fields',outer.shape,flush=True)
    O=skin(outer);I=skin(inner(0))
    LIP=skin(inner(-1.05));GR_O=skin(inner(-1.25));GR_I=skin(inner(.1))
    shell=O-I
    up=box(0,200,-200,200,SP,60);dn=box(0,200,-200,200,-90,SP)
    front=shell^up;back=shell^dn
    back=back+((LIP-I)^box(0,200,-200,200,SP-.5,SP+1.5))^O
    # ---- front: flat seat for the gimbal flange, stick opening, clamp bosses, joint posts
    zt=lambda x,y:zsurf(outer,x,y,True)
    seat=(box(GX-FL[0]-1.5,GX+FL[0]+1.5,GY-FL[1]-1.5,GY+FL[1]+1.5,FZ[1],8))^O
    front=front+seat
    front=front-box(GX-FL[0]-.25,GX+FL[0]+.25,GY-FL[1]-.25,GY+FL[1]+.25,-30,FZ[1])   # room for the flange
    front=front-cyl(GX,GY,-30,-3.2,BODY)-cyl(GX,GY,-3.21,12,BODY,BODY+15.25*1.25)
    for x,y in CLAMP:
        front=front+(cyl(x,y,FZ[0],8,3.8)^O)-cyl(x,y,FZ[0]-1,-1.3,1.25)   # 2.5 mm pilot for a thread-forming M3 screw, 1.3 mm skin left
    for x,y in JOINT:
        front=front+(cyl(x,y,SP+.05,8,3.8)^O)-cyl(x,y,SP-1,SP+6.5,2.0)
    # arm switch: 6.5 mm hole, 14 mm recess for the nut, right grip only
    sw=cyl(TX,TY,-14,12,3.3)+cyl(TX,TY,zt(TX,TY)-1.0,12,7.2)
    # ---- back: bosses to the lugs and to the front, countersunk M3 from the back
    zbk=lambda x,y:zsurf(outer,x,y,False)
    LS=[]
    for (y0,y1),y in LUGS:
        x=58.5;z=zbk(x,y);LS.append((x,y,z,-33.15))
        back=back+(cyl(x,y,-60,-33.15,4.2)^O)
    for (x,y),L in zip(JOINT,JL):
        z=zbk(x,y);seat=SP+6-L;LS.append((x,y,z,SP,seat,L))
        back=back+(cyl(x,y,-60,SP,4.6)^O)
        back=back-cyl(x,y,-70,SP+1,1.7)-cyl(x,y,-70,seat,3.1)          # socket head M3 (5.5 mm), 6.2 mm recess
    for x,y,z,ztop in [q for q in LS if len(q)==4]:
        back=back-cyl(x,y,-70,ztop+1,1.7)-cyl(x,y,z-5,z+.4,3.25)-cyl(x,y,z+.4,z+.4+1.65,3.25,1.6)   # countersunk M3, 90 degrees
    front=front-((GR_O-GR_I)^box(0,200,-200,200,SP-1,SP+1.7))   # groove last, so it also clears the posts
    # cut the lugs and keep the joint side clear of the centre box
    front=front-LUGCUT;back=back-LUGCUT
    zin=zsurf(inner(0),*VIB,False)+.8;vib=(cyl(*VIB,zin-3,zin+2.2,6.6)-cyl(*VIB,zin,zin+4,5.25)-box(VIB[0]-1.5,VIB[0]+1.5,VIB[1]-9,VIB[1],zin,zin+5))^O   # flat floor, 10.5 mm ring, slot for the wires
    global VIBZ;VIBZ=zin
    return front,back,sw,vib,LS,O
def clamp():
    """bar that presses the gimbal flange edge against the front; screw M3x8 through the round end"""
    L=11.5;b=(box(-10,10,-L/2-3.6+3.6-1.0,L/2,0,2.6))   # placeholder outline, refined below
    bar=box(-11,11,-6,5.5,0,2.6)+cyl(0,5.5,0,2.6,3.8)
    bar=bar-cyl(0,5.5,-1,4,1.7)
    return bar
if __name__=='__main__':
    import time;t0=time.time()
    front,back,sw,vib,LS,O=build();print('built',round(time.time()-t0),'s',flush=True)
    import pickle
    def tm(o):me=o.to_mesh();return trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts),process=True)
    R={'front':front,'back':back,'sw':sw,'vib':vib,'O':O}
    pickle.dump({k:(np.array(v.to_mesh().vert_properties)[:,:3],np.array(v.to_mesh().tri_verts)) for k,v in R.items()}|{'LS':LS},open('/home/claude/gp/grip_raw.pkl','wb'))
    for k,v in R.items():print(k,round(v.volume()/1000,1),'cm3',len(v.decompose()),'pieces')

def clampbar():
    """presses the gimbal flange edge against the front. Assembly position for the +y clamp: boss at (GX, GY+28.8)"""
    y0=GY+28.8;bar=box(GX-7.5,GX+7.5,GY+19.4,y0,-8.1,FZ[0])+cyl(GX,y0,-8.1,FZ[0],3.8)
    bar=bar-cyl(GX,y0,-9,0,1.7)
    return bar
