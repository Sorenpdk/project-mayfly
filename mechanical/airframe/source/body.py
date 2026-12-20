import sys,os,numpy as np
sys.argv=['x','none'];os.chdir('/home/claude/drone')
s=open('a2.py').read();s=s[:s.index("def P1():")]
s=s.replace('exec(src)','src=src.replace("S=.95\\n","S=4.\\n").replace(",S,dtype",",4.,dtype");exec(src)')
exec(s);os.chdir('/home/claude/print');os.makedirs('stl',exist_ok=True)
import trimesh
from scipy import ndimage
YB=-58.  # board centre
def grid(x0,x1,y0,y1,z0,z1,st):
    global xs,ys,zs,X,Y,Z,AX,S
    S=st;xs=np.arange(x0,x1,S,dtype=np.float32);ys=np.arange(y0,y1,S,dtype=np.float32);zs=np.arange(z0,z1,S,dtype=np.float32)
    Z,Y,X=np.meshgrid(zs,ys,xs,indexing='ij');AX=np.abs(X)
def bx(x0,x1,y0,y1,z0,z1,m=False):
    P=AX if m else X;return np.maximum(np.maximum(np.maximum(x0-P,P-x1),np.maximum(y0-Y,Y-y1)),np.maximum(z0-Z,Z-z1))
U=np.minimum;I=np.maximum
def Ui(*a):
    r=a[0]
    for q in a[1:]:r=np.minimum(r,q)
    return r
def In(*a):
    r=a[0]
    for q in a[1:]:r=np.maximum(r,q)
    return r
TB=(((28,46.6,5.2),(101,78,7.9)),((28,-39.8,-2.9),(101,-62,-2.1)))
def rod(p,q,r,h0,h1):
    p,q=np.array(p,float),np.array(q,float);u=q-p;L=np.linalg.norm(u);u/=L;h=(AX-p[0])*u[0]+(Y-p[1])*u[1]+(Z-p[2])*u[2]
    d=np.sqrt(np.maximum((AX-p[0])**2+(Y-p[1])**2+(Z-p[2])**2-h*h,0))-r;return In(d,h0-h,h-(L-h1))
def fields():
    b=loft([(112,11,-5,7),(104,19,-3,12),(88,27,-1,18.5),(62,33,0,24),(30,34.5,0,26),(-45,34.5,0,26),(-78,30,2,21.5),(-102,21,5,14),(-114,14,7,8)],5)
    b=smax(b,AX*.80+Z*.62-32.6,1.6);b=smax(b,AX*.72-Z*.70-33.4,1.6);b=smax(b,Z*.985+(Y-30)*.17-26.2,2)
    def am(a,c,ra,rc,z0,z1,ta,tb):
        d,h=seg2(a,c,ra,rc);z=z0+(z1-z0)*h;t=ta+(tb-ta)*h;e=rmax(d,np.abs(Z-z)-t,2.2);return smax(e,(d+np.abs(Z-z))*.71-1.2,1.2)
    def pd(x,y,z):
        q=np.hypot(AX-x,Y-y)-16.5;return smax(rmax(q,np.abs(Z-z)-9.6,2.2),(q+np.abs(Z-z))*.71-4.0,1.2)
    a1=am((22,44),(101,78),17,12,5,7.9,11,9.7);a2=am((22,-38),(101,-62),17,12,-3,-2.1,11,9.7)
    f=smin(smin(a1,pd(101,78,7.9),9),blade(101,75,6,-40,4,-11,12,4.0,4.5),6)
    r=smin(smin(a2,pd(101,-62,-2.1),9),blade(101,-64,-4,-40,4,-8,12,4.0,4.5),6)
    body=smin(b,np.minimum(f,r),13);cut=AX-(52+.22*(Y-60)*(Y>0)-.12*(Y+50)*(Y<0));seam=Z+7.5-.035*(Y+20)
    return b,body,cut,seam
def save(n,d,up=None,faces=90000):
    d=d.astype(np.float32);d=np.where(np.abs(d)<2e-3,np.float32(2e-3),d);d[0]=d[-1]=np.maximum(d[0],.1);
    for ax in range(3):
        e=np.moveaxis(d,ax,0);e[0]=np.maximum(e[0],.05);e[-1]=np.maximum(e[-1],.05)
    so=d<0;co=ndimage.distance_transform_edt(so)*S>.55;ke=ndimage.distance_transform_edt(~co)*S<=1.25      # drop anything thinner than about 1 mm
    d=np.where(so&~ke,np.float32(.15),d)
    lab,k=ndimage.label(d<0)
    if k>1:
        c=np.bincount(lab.ravel());c[0]=0;g=c.argmax();print('   ',n,'loose bits dropped:',[int(round(q*S**3)) for q in sorted(c)[::-1][1:k][:5]],'mm3');d=np.where((lab>0)&(lab!=g),np.float32(.05),d)
    im=vtk.vtkImageData();im.SetDimensions(len(xs),len(ys),len(zs));im.SetSpacing(S,S,S);im.SetOrigin(float(xs[0]),float(ys[0]),float(zs[0]));im.GetPointData().SetScalars(numpy_to_vtk(np.clip(d,-5,5).ravel(),deep=True))
    f=vtk.vtkFlyingEdges3D();f.SetInputData(im);f.SetValue(0,0);f.ComputeNormalsOff();f.Update();p=f.GetOutput()
    v=vtk_to_numpy(p.GetPoints().GetData()).astype(float);t=vtk_to_numpy(p.GetPolys().GetData()).reshape(-1,4)[:,1:]
    m=trimesh.Trimesh(v,t,process=True);m.update_faces(m.nondegenerate_faces());m.merge_vertices()
    if len(m.faces)>faces:
        q=m.simplify_quadric_decimation(face_count=faces)
        if q.is_watertight:m=q
        else:print('   ',n,'kept full mesh')
    if m.volume<0:m.invert()
    fin(n,m,up);return m
OUT={}
def fin(n,m,up=None):
    m.export(f'asm_{n}.stl');q=m.copy()
    if up is not None:q.apply_transform(trimesh.geometry.align_vectors(up,(0,0,1)))
    q.apply_translation([-q.bounds[:,0].mean(),-q.bounds[:,1].mean(),-q.bounds[0][2]]);q.export(f'stl/{n}.stl')
    print(f'{n:18s} print size {q.extents.round(0)} mm, closed {m.is_watertight}, {m.volume/1000:.0f} cm3, parts {m.body_count}, faces {len(m.faces)}');OUT[n]=m
W=2.2;SP=-30.
def body_parts(st):
    for piece,(y0,y1) in (('front',(SP-8,114)),('rear',(-117,SP+6))):
        grid(-62,62,y0,y1,-29,29,st);b,body,cut,seam=fields()
        chin=smax(bx(0,27.5,-90.5,-28.2,-20.5,-9,True),(AX+np.abs(Z+12))*.71-24.5,1)
        sc=bx(26,44.5,-89,-60,-9.2,11,True);sc=smax(sc,AX*.75-Z*.66-34.6,1);sc=smax(sc,(AX-30)*.6-(Y+89)*.8-6,1)
        out=smin(smin(body,sc,3),chin,2)
        t=np.clip((Y-60)/8,0,1);cav=b+W+2.0*t
        # visor and lens pocket
        vis=np.maximum(70-Y+.55*np.abs(Z-1)+.10*AX,np.abs(Z+1)-12.5+.06*(Y-70))
        lens_=np.hypot(X,Z+4)
        pocket=In(vis-.2,-(b+1.8));
        # shell
        shell=In(out,-In(cav,0*Z-1))
        frame=In(bx(0,27.3,-90.3,-28.4,-30,-14.5,True),out)
        shell=U(shell,frame)
        shell=In(shell,-bx(0,25.4,-88.7,-29.5,-17.35,5,True))           # seat of the heatsink
        shell=In(shell,-bx(0,23.5,-86.8,-31.8,-40,-10,True))              # window for the fins
        shell=In(shell,-pocket,-In(lens_-7.7,90-Y))
        for p,q in TB:shell=In(shell,-rod(p,q,8.2,-.5,-5))
        shell=In(shell,-bx(0,22.0,8-38,8+38,-21.9,21.9,True))          # battery
        shell=In(shell,-bx(0,23.1,YB-27.2,YB+27.2,-13,9,True))          # boards
        # air: scoop mouth, window into the body, side vents
        mouth=In(bx(27,42.5,-87,-62,-7,14,True),-7+.75*np.maximum(AX-33,0)-Z,sc+1.6*(AX>30)*0);mouth=In(mouth,np.minimum(-(b-.0),Z-1.5))
        side=In(AX-44.5,-89-Y,Y+60,AX*.75-Z*.66-34.6,(AX-30)*.6-(Y+89)*.8-6)   # scoop outside, without its top
        mouth=In(mouth,side+1.9)
        shell=In(shell,-mouth)
        vent=np.maximum(np.maximum(np.abs(((Y+.8*Z+4)/7.5)%1-.5)*7.5-1.5,np.abs(Y+4)-19),np.maximum(np.abs(Z-3.5)-5,-(b+3.2)));shell=In(shell,-vent)
        shell=In(shell,cut)
        # stripes, 0.6 mm proud
        st_=In(body-.6,np.abs(AX-(12.6+.035*(Y+110)))-.9,6-Z,Y-58,-(Y+104),-(body+1));la=In(body-.6,np.abs(Y+97)-3.2,AX-9,4-Z,-(body+1))
        up=U(shell,U(st_,la));ysp=(Y-SP) if piece=='rear' else (SP-Y)
        keep=-bx(0,22.2,-30.2,46.2,-22.1,22.1,True)
        holes=np.maximum(1,1)
        # tongue behind the seam (belly) and behind the split (rear pieces)
        band=In(cav-.0,-(cav+1.4))
        tg=In(band,np.abs(seam+1.0)-3.6,np.abs(Y-5.2)-29.8,24.5-AX);tg=In(tg,np.minimum(-(cav+.18),seam+.12))
        for p,q in TB:tg=In(tg,-rod(p,q,8.4,-8,-5))
        tg=In(tg,-bx(27-3,45,-89,-60,-12,14,True),-bx(0,25.6,-89,-30,-30,9,True),cut+3)
        fit=In(0*Z+1) if False else None
        def piecewise(sh,side):
            d=In(sh,ysp);
            if piece=='rear':
                k=In(band,np.abs(Y-SP)-3.5,24.5-AX,Z-16.2,7.3-Z);k=In(k,np.minimum(-(cav+.18),Y-SP));k=In(k,side+.6) if side is not None else k
                for p,q in TB:k=In(k,-rod(p,q,8.4,-8,-5))
                d=U(d,k)
            return d
        upper=piecewise(up,-seam+.12);belly=In(shell,ysp)
        upper=In(upper,np.where(Y>SP-9,-seam+.12,-seam+.12));belly=In(belly,seam+.12)
        tgp=In(tg,(SP+4.5-Y) if piece=='front' else (Y-SP+4.5))
        belly=U(belly,tgp)
        fr=piece=='front'
        save(f'upper_{piece}',upper,(0,1,0))
        save(f'belly_{piece}',belly,None)
        if fr:
            v=In(b-.5,vis,-(b+1.6),-(lens_-7.7));save('visor',v,(0,1,0))
def arm_parts(st):
    for nm,(x0,x1,y0,y1),k in(('front_right',(44,122,40,99),0),('rear_right',(44,122,-83,-28),1)):
        grid(x0,x1,y0,y1,-44,24,st);b,body,cut,seam=fields();x,y,z=((101,78,7.9),(101,-62,-2.1))[k]
        d=In(body,-cut+.3,-rod(*TB[k],8.2,-.5,14),-In(np.hypot(X-x,Y-y)-3.1,z+1.5-Z))
        m=save('arm_'+nm,d,(0,0,-1))
        q=m.copy();q.apply_transform(np.diag([-1,1,1,1]));q.invert() if q.volume<0 else None;fin('arm_'+nm.replace('right','left'),q,(0,0,-1))
st=float(os.environ.get('ST','.5'));body_parts(st);arm_parts(min(st,.5))
