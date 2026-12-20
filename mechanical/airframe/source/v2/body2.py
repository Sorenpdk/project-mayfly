import os,sys
src=open('/home/claude/print/p.py').read();src=src[:src.index("W=2.2;SP=-30.")];exec(src);os.chdir('/home/claude/print2')
GROW=2.5;W=1.7;SPU=-13.;SPB=-28.2;YB=-59.5;ZMB=-14.;FCZ=-2.4
BAT=(23.,-27.,50.,23.)     # half width, y0, y1, half height
LF,LR=[float(np.linalg.norm(np.subtract(q,p))) for p,q in TB]
MOT=((101,78,17.5),(101,-62,7.5))
CL=11.7;HB=13.;BOLTS=(35.,49.)
def frame(k):
    p,q=[np.array(v,float) for v in TB[k]];u=(q-p)/np.linalg.norm(q-p);n=np.array([-u[1],u[0]])/np.hypot(u[0],u[1])
    h=(AX-p[0])*u[0]+(Y-p[1])*u[1];pr=(AX-p[0])*n[0]+(Y-p[1])*n[1];return h,pr,p[2]+h*u[2],p,u,n
def vc(x,y,r,m=True):return np.hypot((AX if m else X)-x,Y-y)-r
def fields():
    b=loft([(112,11,-5,7),(104,19,-3,12),(88,27,-1,18.5),(62,33,0,24),(30,34.5,0,26),(-45,34.5,0,26),(-78,30,2,21.5),(-102,21,5,14),(-114,14,7,8)],5)
    b=smax(b,AX*.80+Z*.62-32.6,1.6);b=smax(b,AX*.72-Z*.70-33.4,1.6);b=smax(b,Z*.985+(Y-30)*.17-26.2,2)-GROW
    def am(a,c,ra,rc,z0,z1,ta,tb):
        d,h=seg2(a,c,ra,rc);z=z0+(z1-z0)*h;t=ta+(tb-ta)*h;e=rmax(d,np.abs(Z-z)-t,2.2);return smax(e,(d+np.abs(Z-z))*.71-1.2,1.2)
    def pd(x,y,z):
        q=np.hypot(AX-x,Y-y)-17.2;return smax(rmax(q,np.abs(Z-z)-9.6,2.2),(q+np.abs(Z-z))*.71-4.0,1.2)
    a1=am((22,44),(101,78),20.5,12.5,5,7.9,13,9.7);a2=am((22,-38),(101,-62),20.5,12.5,-3,-2.1,13,9.7)
    f=smin(smin(a1,pd(101,78,7.9),9),blade(101,75,6,-40,0,-11,12,4.2,4.6),6)
    r=smin(smin(a2,pd(101,-62,-2.1),9),blade(101,-64,-4,-40,0,-8,12,4.2,4.6),6)
    body=smin(b,np.minimum(f,r),13);cut=AX-(53+.22*(Y-60)*(Y>0)-.12*(Y+50)*(Y<0));seam=Z+7.5-.035*(Y+20)
    return b,body,cut,seam
def capreg(k,g=0.):
    h,pr,zc,*_=frame(k);return In(7-g-h,h-40,np.abs(pr)-19.5-g,Z-zc+.25-g)
def clampholes(k):
    """screw holes of one arm root: up to the tube centre from below, inserts above"""
    h,pr,zc,p,u,n=frame(k);r=1e9
    for s in(-1,1):
        x,y=p[:2]+u[:2]*HB+n*CL*s;r=Ui(r,In(vc(x,y,1.75),Z-zc-.5),In(vc(x,y,3.3),Z-(zc-4.6)),In(vc(x,y,2.05),zc-.5-Z,Z-(zc+6.6)))
    x,y=p[:2]+u[:2]*HB;return Ui(r,In(vc(x,y,1.75),Z-zc),In(vc(x,y,3.3),Z-(zc-10.9)))
HATCH=((30.9,-23.2),(29.1,66.5));TAIL=(22.1,-92.2)
def allbody(y0,y1,st):
    grid(-64,64,y0,y1,-34,31,st);b,body,cut,seam=fields()
    chin=smax(bx(0,27.5,-89.6,SPB+.3,-22.5,-10,True),(AX+np.abs(Z+14))*.71-25.5,1)
    ear=1e9
    for y in(-41,-76):ear=U(ear,In(vc(27.4,y,5.2),Z+12,-23-Z))
    sc=bx(26,45.5,-93.5,-64.5,-10.6,11.5,True);sc=smax(sc,AX*.75-Z*.66-36.4,1);sc=smax(sc,(AX-31)*.6-(Y+93.5)*.8-6,1)
    out=smin(smin(smin(body,sc,3),chin,2),ear,2)
    t=np.clip((Y-60)/8,0,1);cav=b+W+2.0*t
    fill=1e9
    for k in(0,1):
        h,pr,zc,*_=frame(k);fill=U(fill,In(7-h,np.abs(pr)-16.5,np.abs(Z-zc)-13))
    shell=In(out,np.minimum(-cav,fill))
    shell=U(shell,In(bx(0,28.6,-89.4,SPB+.3,-34,-16.4,True),out))                       # heatsink frame
    for x,y in HATCH:shell=U(shell,In(vc(x,y,4.3),np.abs(seam)-30,Z-2.5,out))             # hatch screw columns
    shell=U(shell,In(vc(*TAIL,4.3),Z-1.5,out))
    shell=U(shell,In(bx(24.1,40,SPU-6.5,SPU+6.5,-9,2.6,True),Z-2.6-.0*Y,out))             # bolted joint front to rear
    # camera slot ribs
    rib=In(np.minimum(np.abs(Y-90.4)-1.0,np.abs(Y-95.6)-1.0),15.2-AX,np.abs(Z+3)-17,out);shell=U(shell,rib)
    # space for parts
    shell=In(shell,-bx(0,25.5,YB+1.3-29.4,YB+1.3+29.4,ZMB-5.35,ZMB+6,True))              # heatsink plate
    for y in(-41,-76):shell=In(shell,-In(vc(27.4,y,3.9),ZMB-5.35-Z,Z-ZMB-6),-In(vc(27.4,y,1.75),Z-ZMB),-In(vc(27.4,y,3.2),Z+22.2))
    shell=In(shell,-bx(0,23.6,YB+1.3-27.4,YB+1.3+27.4,-40,-12,True))
    shell=In(shell,-bx(0,BAT[0],BAT[1],BAT[2],-BAT[3],BAT[3],True))
    shell=In(shell,-bx(0,23.2,YB-27.3,YB+27.3,ZMB-5,ZMB+12,True),-bx(0,23.2,YB-23,YB+23,FCZ-5,FCZ+7,True))
    for k in(0,1):shell=In(shell,-rod(*TB[k],8.15,-.5,-5),-clampholes(k))
    for (x,y) in HATCH+(TAIL,):shell=In(shell,-In(vc(x,y,1.75),seam),-In(vc(x,y,3.3),seam+(5.2 if y>-80 else 3.0)),-In(vc(x,y,2.05),-.5-seam,seam-7))
    # joint bolt: head in front, nut trapped behind
    d=np.hypot(AX-28.7,Z+2.6);hexn=np.maximum(np.abs(Z+2.6),np.abs(Z+2.6)*.5+np.abs(AX-28.7)*.866)-2.85
    shell=In(shell,-In(d-1.7,np.abs(Y-SPU)-9),-In(d-3.2,SPU+4.4-Y,Y-SPU-30),-In(hexn,Y-(SPU-3.6),SPU-9-Y))
    mouth=In(bx(27,44,-91.5,-66.5,-8.6,14,True),-8.6+.75*np.maximum(AX-34,0)-Z,np.minimum(-b,Z-1.0))
    side=In(AX-45.5,-93.5-Y,Y+64.5,AX*.75-Z*.66-36.4,(AX-31)*.6-(Y+93.5)*.8-6);shell=In(shell,-In(mouth,side+2.0))
    vent=In(np.abs(((Y+.8*Z+4)/7.5)%1-.5)*7.5-1.5,np.abs(Y+4)-19,np.abs(Z-5)-4.5,-(b+W+.8));vent=In(vent,-bx(24,40,SPU-6.5,SPU+6.5,-9,2.6,True));shell=In(shell,-vent)
    vis=np.maximum(70-Y+.55*np.abs(Z-1)+.10*AX,np.abs(Z+1)-13.5+.06*(Y-70));ln=np.hypot(X,Z+4);b0=b
    shell=In(shell,-In(vis-.2,-(b0+1.8)),-In(ln-7.9,90-Y))
    shell=In(shell,cut,-bx(0,13.2,90,98.6,-17,9,True),-bx(0,18.3,91.4,94.6,-18.4,9.4,True))
    st_=In(body-.8,np.abs(AX-(12.6+.035*(Y+110)))-1.0,6-Z,Y-58,-(Y+104),-(body+1.5));up=U(shell,st_)
    return b,body,cut,seam,cav,up,shell,vis,ln
def upmask(seam,g=.12):
    d=-seam+g
    for k in(0,1):d=In(d,-capreg(k,.3)) if True else d
    return d
def caps(shell,k):return In(shell,capreg(k))
def run(st):
    for piece,(y0,y1) in (('front',(SPU-9,118)),('rear',(-120,SPU+11))):
        b,body,cut,seam,cav,up,shell,vis,ln=allbody(y0,y1,st);fr=piece=='front'
        for k in(0,1):up=In(up,-capreg(k,.3))
        u=In(up,-seam+.12);ysp=(SPU-Y) if fr else (Y-SPU)
        u=In(u,ysp)
        if not fr:   # roof tongue
            band=In(cav,-(cav+1.6));kx=In(band,np.abs(Y-SPU)-8,12-Z,AX-19.5,np.minimum(-(cav+.2),Y-SPU),-bx(0,23.0,-27,50,-23,23,True));u=U(u,kx)
        save(f'upper_{piece}',u,(0,1,0),140000)
        if fr:
            save('visor',In(b-.6,vis,-(b+1.6),-(ln-7.9)),(0,1,0),50000)
            save('clamp_front_right',In(caps(shell,0),-X),(0,0,1),30000)
    for nm,y0,y1 in(('battery_hatch',SPB-4,118),('belly_rear',-120,SPB+14)):
        b,body,cut,seam,cav,up,shell,vis,ln=allbody(y0,y1,st)
        if nm=='battery_hatch':
            d=In(shell,seam+.12,SPB-Y,-capreg(0,.3),-capreg(1,.3))
            band=In(cav,-(cav+1.6));d=U(d,In(band,np.abs(seam+1)-3.6,np.abs(Y-17)-19,24.7-AX,np.minimum(-(cav+.2),seam+.12)))
            save(nm,d,None,110000)
        else:
            d=U(In(shell,seam+.12,Y-SPB+.3),In(caps(shell,1),cut));save(nm,d,(0,0,-1),110000)
def arms(st):
    for nm,(x0,x1,y0,y1),k in(('front_right',(44,123,38,100),0),('rear_right',(44,123,-84,-26),1)):
        grid(x0,x1,y0,y1,-44,24,st);b,body,cut,seam=fields();x,y,z=MOT[k];h,pr,zc,p,u,n=frame(k);L=(LF,LR)[k]
        d=In(body,-cut+.3,Z-z,-rod(*TB[k],8.15,-.5,14.8))
        for s in(-1,1):
            for t in(-1,1):d=In(d,-vc(x+8*s,y+8*t,1.75),-In(vc(x+8*s,y+8*t,3.2),Z-(z-4.2)))
        d=In(d,-In(vc(x,y,4.2),z-3-Z))                                     # shaft end
        wx,wy=p[:2]+u[:2]*(L-19);d=In(d,-In(vc(wx,wy,3.8),zc-Z))              # motor wires
        for hb in BOLTS:
            bx_,by_=p[:2]+u[:2]*hb;d=In(d,-In(vc(bx_,by_,1.75),Z-zc),-In(vc(bx_,by_,3.2),Z-(zc-10.4)))
        d=In(d,-rod(*TB[k],1.6,L-16,3))                                      # aerial wire to the leg
        pts=[np.array(v,float) for v in (((100,77.6,7.9),(101,75,6),(101,65.4,-34.5)) if k==0 else ((100,-61.7,-2.1),(101,-64,-4),(101,-70.8,-34.5)))]
        for a,c in zip(pts,pts[1:]):                                        # aerial wire down the leg, closed at the tip
            ba=c-a;hh=np.clip(((X-a[0])*ba[0]+(Y-a[1])*ba[1]+(Z-a[2])*ba[2])/(ba@ba),0,1);d=In(d,-(np.sqrt((X-a[0]-ba[0]*hh)**2+(Y-a[1]-ba[1]*hh)**2+(Z-a[2]-ba[2]*hh)**2)-1.6))
        m=save('arm_'+nm,d,(0,0,-1),120000);q=m.copy();q.apply_transform(np.diag([-1,1,1,1]));q.invert() if q.volume<0 else None;fin('arm_'+nm.replace('right','left'),q,(0,0,-1))
    q=trimesh.load('asm_clamp_front_right.stl');q.apply_transform(np.diag([-1,1,1,1]));q.invert() if q.volume<0 else None;fin('clamp_front_left',q,(0,0,1))
if __name__=='__main__':
    st=float(os.environ.get('ST','.5'))
    print('tube lengths to motor axis',round(LF,1),round(LR,1))
    # plastic left around each insert and bolt
    grid(20,110,-80,90,-24,24,1.);b,body,cut,seam=fields()
    from scipy.interpolate import RegularGridInterpolator as G
    fb=G((zs,ys,xs),body)
    for k in(0,1):
        p,q=[np.array(v,float) for v in TB[k]];u=(q-p)/np.linalg.norm(q-p);n=np.array([-u[1],u[0]])/np.hypot(u[0],u[1])
        for s in(-1,1):
            c=p[:2]+u[:2]*HB+n*CL*s;zc=p[2]+HB*u[2];print('arm',k,'side',s,c.round(1),'room at insert top',round(-float(fb((zc+6.6,c[1],c[0]))),1),'middle',round(-float(fb((zc+3,c[1],c[0]))),1),'screw seat',round(-float(fb((zc-4.6,c[1],c[0]))),1))
        for hb in(HB,)+BOLTS:
            c=p+u*hb;print('   tube bolt',hb,'skin below tube',round(-float(fb((c[2]-8,c[1],c[0]))),1),'above',round(-float(fb((c[2]+8,c[1],c[0]))),1))
    run(st);arms(st)
