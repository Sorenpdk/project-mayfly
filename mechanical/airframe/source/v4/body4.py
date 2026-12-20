"""Body version 3: smooth skins from the shape formulas, every cut done exactly on the meshes (no teeth on edges)"""
import os,sys,gc,math
src=open('/home/claude/print2/body2.py').read();src=src[:src.index("if __name__=='__main__':")];exec(src);os.chdir('/home/claude/print4');os.makedirs('stl',exist_ok=True)
import manifold3d as m3
W=1.3                                  # three printed lines, was 1.7
def fields():                          # as version 3, but slimmer arms, motor pods and legs
    b=loft([(112,11,-5,7),(104,19,-3,12),(88,27,-1,18.5),(62,33,0,24),(30,34.5,0,26),(-45,34.5,0,26),(-78,30,2,21.5),(-102,21,5,14),(-114,14,7,8)],5)
    b=smax(b,AX*.80+Z*.62-32.6,1.6);b=smax(b,AX*.72-Z*.70-33.4,1.6);b=smax(b,Z*.985+(Y-30)*.17-26.2,2)-GROW
    def am(a,c,ra,rc,z0,z1,ta,tb,cr=1.2):
        d,h=seg2(a,c,ra,rc);z=z0+(z1-z0)*h;t=ta+(tb-ta)*h;e=rmax(d,np.abs(Z-z)-t,2.2);return smax(e,(d+np.abs(Z-z))*.71-cr,1.2)
    def arm2(a,c,z0,z1):
        a=np.array(a,float);c=np.array(c,float);q=.56;m=a+(c-a)*q;zm=z0+(z1-z0)*q
        return smin(am(a,m,21,11.2,z0,zm,13,10.6),am(m,c,11.2,11.2,zm,z1,10.6,9.6,1.6),3)
    def pd(x,y,z):
        q=np.hypot(AX-x,Y-y)-16.0;return smax(rmax(q,np.abs(Z-z)-9.6,2.2),smax((q+np.abs(Z-z))*.71-4.0,(q-(Z-z))*.71-1.6,1),1.2)
    a1=arm2((22,44),(101,78),5,7.9);a2=arm2((22,-38),(101,-62),-3,-2.1)
    f=smin(smin(a1,pd(101,78,7.9),6),blade(101,75,6,-40,0,-10,9.5,3.3,4.2),5)
    r=smin(smin(a2,pd(101,-62,-2.1),6),blade(101,-64,-4,-40,0,-7,9.5,3.3,4.2),5)
    body=smin(b,np.minimum(f,r),13);cut=AX-(53+.22*(Y-60)*(Y>0)-.12*(Y+50)*(Y<0));seam=Z+7.5-.035*(Y+20)
    return b,body,cut,seam
MF=m3.Manifold
HATCH=((30.9,-22.2),(27.4,74.0));SPB=-26.7;SPU=-11.5;BAT=(23.,-25.2,51.6,23.)
# video board 44 x 34 mm, M2 holes 38 x 28, underside at z = 8; GPS board 30 x 30 mm, holes 25 x 25, underside at z = 11.5. z here = top of the board
VID=tuple((19.,71+q,9.6) for q in(-14,14));GPS=tuple((12.5,-89+q,13.1) for q in(-12.5,12.5))
def skin(d):
    d=d.astype(np.float32);d=np.where(np.abs(d)<1e-3,np.float32(1e-3),d)
    for ax in range(3):
        e=np.moveaxis(d,ax,0);e[0]=np.maximum(e[0],.05);e[-1]=np.maximum(e[-1],.05)
    im=vtk.vtkImageData();im.SetDimensions(len(xs),len(ys),len(zs));im.SetSpacing(S,S,S);im.SetOrigin(float(xs[0]),float(ys[0]),float(zs[0]));im.GetPointData().SetScalars(numpy_to_vtk(np.clip(d,-5,5).ravel(),deep=True))
    f=vtk.vtkFlyingEdges3D();f.SetInputData(im);f.SetValue(0,0);f.ComputeNormalsOff();f.Update();p=f.GetOutput()
    v=vtk_to_numpy(p.GetPoints().GetData()).astype(np.float32);t=vtk_to_numpy(p.GetPolys().GetData()).reshape(-1,4)[:,1:].astype(np.uint32)
    for tt in(t,t[:,::-1]):
        me=m3.Mesh(vert_properties=v,tri_verts=tt.copy());me.merge();o=MF(me)
        if o.status()==m3.Error.NoError and o.volume()>0:break
    assert o.status()==m3.Error.NoError,o.status()
    c=o.decompose();o=max(c,key=lambda q:q.volume());return o.simplify(.012)
def box(x0,x1,y0,y1,z0,z1,m=False):
    b=MF.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0));return b+b.mirror((1,0,0)) if m else b
def place(o,X):return o.transform(np.asarray(X,float)[:3,:4])
def half(n,d):
    """points with n.x < d"""
    n=np.array(n,float);l=np.linalg.norm(n);n/=l;d/=l;a=np.eye(3)[np.argmin(abs(n))];u=np.cross(n,a);u/=np.linalg.norm(u);w=np.cross(n,u);X=np.eye(4);X[:3,0]=u;X[:3,1]=w;X[:3,2]=n;X[:3,3]=n*(d-400)
    return place(MF.cube((800,800,800),True),X)
def allin(*h):
    r=h[0]
    for q in h[1:]:r=r^q
    return r
def cyl_(p0,p1,r,n=64):
    p0,p1=np.array(p0,float),np.array(p1,float);w=p1-p0;L=np.linalg.norm(w);w/=L;a=np.eye(3)[np.argmin(abs(w))];u=np.cross(w,a);u/=np.linalg.norm(u);X=np.eye(4);X[:3,0]=u;X[:3,1]=np.cross(w,u);X[:3,2]=w;X[:3,3]=p0
    return place(MF.cylinder(L,r,r,n),X)
def vc_(x,y,z0,z1,r,m=True,n=64):
    c=MF.cylinder(z1-z0,r,r,n).translate((x,y,z0));return c+c.mirror((1,0,0)) if m else c
def fr(k):
    p,q=[np.array(v,float) for v in TB[k]];u=(q-p)/np.linalg.norm(q-p);hu=u[:2]/np.hypot(*u[:2]);n=np.array([-hu[1],hu[0]]);return p,u,hu,n
def zc_(k,x,y):
    p,u,*_=fr(k);return p[2]+((x-p[0])*u[0]+(y-p[1])*u[1])*u[2]
def mir(o):return o+o.mirror((1,0,0))
def tubebox(k,h0,h1,w,g=0,z0=-60,top=None):
    """box along a tube seen from above; top: height over the tube centre line"""
    p,u,hu,n=fr(k);X=np.eye(4);X[:2,0]=hu;X[:2,1]=n;X[:3,3]=(p[0],p[1],0);l=np.hypot(u[0],u[1]);o=place(box((h0-g)/l,h1/l,-w-g,w+g,z0,60),X)
    if top is not None:o=o^half((-u[2]*u[0],-u[2]*u[1],1),p[2]+top+g-u[2]*(p[0]*u[0]+p[1]*u[1]))
    return o
def cap_(k,g=0.):return mir(tubebox(k,7,40,19.5,g,top=-.25))
def rod_(k,r,h0,h1):p,u,*_=fr(k);return mir(cyl_(p+u*h0,p+u*h1,r,96))
def seamhalf(off):return half((0,-.035,1),-7.5+.7+off)      # seam < off
def prism(poly,z0,z1):return MF.extrude(m3.CrossSection([np.array(poly,float)]),z1-z0).translate((0,0,z0))
def arm_cut():       # inside = body side of the slanted joint
    f=lambda y:53+(.22*(y-60) if y>0 else -.12*(y+50));R_=[(f(-140),-140),(f(-.001),-.001),(f(.001),.001),(f(140),140)]
    return prism(R_+[(-x,y) for x,y in R_[::-1]],-60,60)
def arm_out(g):
    f=lambda y:53+g+(.22*(y-60) if y>0 else -.12*(y+50));return prism([(f(.001),.001),(200,.001),(200,140),(f(140),140)],-60,60),prism([(f(-140),-140),(200,-140),(200,-.001),(f(-.001),-.001)],-60,60)
def out_(n,o,up=None,keep=3.):
    c=o.decompose();c=sorted(c,key=lambda q:-q.volume());big=[q for q in c if q.volume()>keep]
    if len(big)>1:print('   ',n,'separate pieces',[round(q.volume(),1) for q in big])
    o=c[0].simplify(.004);me=o.to_mesh();m=trimesh.Trimesh(np.array(me.vert_properties)[:,:3],np.array(me.tri_verts),process=True)
    fin(n,m,up);return o
def build(st):
    grid(-64,64,-120,118,-34,31,st);b,body,cut,seam=fields()
    BOD8=skin(body-.8)
    chin=smax(bx(0,27.5,-89.6,SPB+.3,-22.5,-10,True),(AX+np.abs(Z+14))*.71-25.5,1);ear=1e9
    for y in(-41,-76):ear=U(ear,In(vc(27.4,y,5.2),Z+12,-23-Z))
    sc=bx(26,45.5,-93.5,-64.5,-10.6,11.5,True);sc=smax(sc,AX*.75-Z*.66-36.4,1);sc=smax(sc,(AX-31)*.6-(Y+93.5)*.8-6,1)
    OUT=skin(smin(smin(smin(body,sc,3),chin,2),ear,2));del body,chin,ear,sc,cut,seam;gc.collect()
    t=np.clip((Y-60)/8,0,1);t=t*t*(3-2*t);tt=np.clip((Y-92)/9,0,1);tt=tt*tt*(3-2*tt);cav=b+W+1.3*t+1.8*tt
    CAV=skin(cav);CAV2=skin(cav+.2);CAV16=skin(cav+1.6);B0=skin(b);B18=skin(b+1.1+.9*tt);B16=skin(b+.9+.9*tt);BM6=skin(b-.6);del b,cav,t;gc.collect()
    shell=OUT-CAV
    vents=MF()
    for i in range(-8,9):      # slanted slots, 3 mm wide
        c=7.5*(i+.5)-4;s=MF.extrude(m3.CrossSection([np.array([(c-1.5-.8*.5,.5),(c+1.5-.8*.5,.5),(c+1.5-.8*9.5,9.5),(c-1.5-.8*9.5,9.5)])]),30)
        # polygon is in (y,z); put it in x
        vents+=place(s,np.array([[0,0,1,22.],[1,0,0,0],[0,1,0,0]]))
    vents=mir(vents^box(0,80,-23,15,-5,20));shell=shell-vents
    add=mir(tubebox(0,7,60,15.2,top=9)^box(0,90,-200,200,-9,60))+mir(tubebox(1,7,60,15.2,top=9))
    add=add-mir(tubebox(1,7,60,16.5,top=-13));add+=box(-27.1,27.1,-89.4,SPB-.3,-34,-16.4)+vc_(27.4,-41,-34,-16.4,5.2)+vc_(27.4,-76,-34,-16.4,5.2)
    for x,y in HATCH:add+=vc_(x,y,-40,2.5,4.3)+box(x,42,y-2.2,y+2.2,-11,2.5,True)
    add+=vc_(*TAIL,-40,1.5,4.3)
    for y in(90.4,95.6):add+=box(15.2,40,y-1,y+1,-20,14,True)
    for k in(0,1):                       # solid collar around the clamp screws, so their holes stay closed
        p,u,hu,n=fr(k)
        for sg in(-1,1):
            x,y=p[:2]+u[:2]*HB+n*CL*sg;add+=vc_(x,y,-40,zc_(k,x,y),4.5)^cap_(k)
    for x,y,z in VID+GPS:add+=vc_(x,y,z,40,2.75)                              # posts for the video board and the GPS board
    joint=box(24.1,40,SPU-8.5,SPU+6.5,-9,2.6,True);shell0=shell+(add^OUT);shell=shell0+(joint^OUT)
    sub=box(-25.5,25.5,YB+1.3-29.4,YB+1.3+29.4,ZMB-5.35,ZMB+6)+box(-23.6,23.6,YB+1.3-27.4,YB+1.3+27.4,-40,-12)
    for y in(-41,-76):sub+=box(20,27.4,y-3.9,y+3.9,ZMB-5.35,ZMB+6,True)+vc_(27.4,y,ZMB-5.35,ZMB+6,3.9)+vc_(27.4,y,-50,ZMB,1.75)+vc_(27.4,y,-50,-22.2,3.2)
    sub+=box(-BAT[0],BAT[0],BAT[1],BAT[2],-BAT[3],BAT[3])+box(-23.2,23.2,YB-27.3,YB+27.3,ZMB-5,ZMB+12)+box(-23.2,23.2,YB-23,YB+23,FCZ-5,FCZ+7)
    for k in(0,1):
        sub+=rod_(k,8.15,-.5,90);p,u,hu,n=fr(k)
        for s in(-1,1):
            x,y=p[:2]+u[:2]*HB+n*CL*s;z=zc_(k,x,y);sub+=vc_(x,y,-60,z+.5,1.75)+vc_(x,y,-60,z-4.6,3.3)+vc_(x,y,z-.5,z+6.6,2.05)
        x,y=p[:2]+u[:2]*HB;z=zc_(k,x,y);sub+=vc_(x,y,-60,z,1.75)+vc_(x,y,-60,z-10.9,3.3)
    for x,y in HATCH+(TAIL,):
        z=-7.5+.035*(y+20);sub+=vc_(x,y,-60,z+.2,1.75)+vc_(x,y,-60,z-(5.2 if y>-80 else 3.0),3.3)+vc_(x,y,z-.5,z+7,2.05)
    for x,y,z in VID+GPS:sub+=vc_(x,y,z-1,z+5,1.6)
    for i in range(5):sub+=box(-10+5*i-1.4,-10+5*i+1.4,60,80,-40,-15)      # air in below the video board
    hexa=[(28.7+3.29*math.cos(a),0,-2.6+3.29*math.sin(a)) for a in np.radians(np.arange(6)*60)]
    nut=MF.hull_points(np.array([(x,y,z) for x,_,z in hexa for y in(SPU-6.3,SPU-3.5)]+[(21.,y,z) for y in(SPU-6.3,SPU-3.5) for z in(-5.45,.25)]))
    sub0=sub;jb=mir(cyl_((28.7,SPU-7.8,-2.6),(28.7,SPU+9,-2.6),1.7)+cyl_((28.7,SPU+4.4,-2.6),(28.7,SPU+30,-2.6),3.2)+nut)
    sub+=jb;c8=.75;mouth=box(27,44.8,-92.2,-65.8,-9.3,14)^half((.75,0,-1),9.3+.75*34)
    mouth=allin(mouth,half((1,0,0),44.2),half((0,-1,0),92.2),half((0,1,0),-65.8),half((.75,0,-.66),35.1),half((.6,-.8,0),18.6+.8*93.5+6-1.3))
    sub+=mir(mouth-(B0^box(-80,80,-200,200,1.0,60)))
    vis=allin(half((.1,-1,.55),-70+.55),half((.1,-1,-.55),-70-.55),half((-.1,-1,.55),-70+.55),half((-.1,-1,-.55),-70-.55),half((0,.06,1),13.5-1+4.2),half((0,.06,-1),13.5+1+4.2))
    visg=allin(half((.1,-1,.55),-69.8+.55),half((.1,-1,-.55),-69.8-.55),half((-.1,-1,.55),-69.8+.55),half((-.1,-1,-.55),-69.8-.55),half((0,.06,1),12.7+4.2),half((0,.06,-1),14.7+4.2))
    ln=cyl_((0,90,-4),(0,140,-4),7.3,96);win=allin(half((.1,-1,.55),-70+.55-4.6),half((.1,-1,-.55),-70-.55-4.6),half((-.1,-1,.55),-70+.55-4.6),half((-.1,-1,-.55),-70-.55-4.6),half((0,.06,1),13.5-1+4.2-4),half((0,.06,-1),13.5+1+4.2-4),half((0,-1,0),-97.5));sub+=ln+win+(visg-B18)+box(-13.2,13.2,90,98.6,-17,9)+box(-18.3,18.3,91.4,94.6,-18.4,9.4)
    whole=(shell0-(sub-jb)-(jb^box(-21,21,-40,40,-40,40)))^arm_cut();shell=(shell-sub)^arm_cut()
    strip=mir(prism([(12.6+.035*(y+110)+d,y) for y,d in((-104,-1),(-104,1),(58,1),(58,-1))],6,60))
    UP=shell+((BOD8^strip)-B18-sub)
    reg=lambda g:box(29.5-g,60,-96,-64+g,-11.6-g,14,True)+box(-60,60,-140,-98.4+g,-60,60);above=(MF.cube((400,400,400),True)-seamhalf(.12))+reg(0);below=seamhalf(-.12)-reg(.25);c0,c1=cap_(0,.3),cap_(1,.3);UP=(UP^above)-c0-c1
    out_('upper_front',UP^half((0,-1,0),-SPU),(0,1,0))
    tong=(CAV2-CAV16)^box(-19.5,19.5,SPU-3,SPU+8,12,60);tong=tong-box(-23,23,-27,50,-23,23);root=((CAV-CAV16)+(OUT-CAV))^box(-19.5,19.5,SPU-8,SPU,12,60)
    out_('upper_rear',(UP^half((0,1,0),SPU))+tong+(root^half((0,1,0),SPU)),(0,1,0))
    UP1=((whole+((BOD8^strip)-B18-sub))^above)-c0-c1;out_('upper_one_piece',UP1,(0,0,-1))
    out_('visor',(BM6^vis)-B16-ln,(0,1,0))
    out_('clamp_front_right',shell^cap_(0)^box(0,90,-200,200,-60,60),(0,0,1))
    hatch=(shell^below^half((0,-1,0),-SPB))-c0-c1
    lip=((CAV2-CAV16)^seamhalf(2.6)^box(24.7,60,-2,36,-40,20,True))-seamhalf(-4.6);lipr=((CAV-CAV16)^below^box(24.7,60,-2,36,-40,20,True))-seamhalf(-4.6)
    out_('battery_hatch',hatch+(lip+lipr),None)
    out_('belly_rear',(shell^below^half((0,1,0),SPB-.3))+(shell^cap_(1)),(0,0,-1))
def armparts(st):
    ac=arm_out(.3)
    for nm,(x0,x1,y0,y1),k in(('front_right',(44,123,38,100),0),('rear_right',(44,123,-84,-26),1)):
        grid(x0,x1,y0,y1,-44,24,st);b,body,cut,seam=fields();o=skin(body);x,y,z=MOT[k];p,u,hu,n=fr(k);L=(LF,LR)[k]
        s=cyl_(p-u*.5,p+u*(L-14.8),8.15,96)+vc_(x,y,z-3,60,4.2,False)
        for a in(-8,8):
            for c in(-8,8):s+=vc_(x+a,y+c,-60,60,1.75,False)+vc_(x+a,y+c,-60,z-4.2,3.2,False)
        wx,wy=p[:2]+u[:2]*(L-19);s+=vc_(wx,wy,zc_(k,wx,wy),60,3.8,False)
        for hb in BOLTS:
            a,c=p[:2]+u[:2]*hb;zz=zc_(k,a,c);s+=vc_(a,c,-60,zz,1.75,False)+vc_(a,c,-60,zz-10.4,3.2,False)
        s+=cyl_(p+u*(L-16),p+u*(L-1),1.6,32);pts=((100,77.6,7.9),(101,75,6),(101,66.2,-34.5)) if k==0 else ((100,-61.7,-2.1),(101,-64,-4),(101,-70.0,-34.5))
        for a,c in zip(pts,pts[1:]):s+=cyl_(a,c,1.6,32)+MF.sphere(1.6,32).translate(a)
        o=(o^ac[k]^box(0,200,-200,200,-60,z))-s
        out_('arm_'+nm,o,(0,0,-1));out_('arm_'+nm.replace('right','left'),o.mirror((1,0,0)),(0,0,-1))
    q=trimesh.load('asm_clamp_front_right.stl');q.apply_transform(np.diag([-1,1,1,1]));q.invert() if q.volume<0 else None;fin('clamp_front_left',q,(0,0,1))
if __name__=='__main__':st=float(os.environ.get('ST','.5'));build(st);armparts(min(st,.5))
