import sys;sys.argv=['x','none']
src=open('d.py').read()
src=src.replace("S=.8\n","S=.95\n").replace("np.arange(-60,60.1,S","np.arange(-128,128.1,S").replace("np.arange(-165,120,S","np.arange(-128,128,S").replace("np.arange(-62,62,S","np.arange(-50,42,S")
exec(src)
AY=np.abs(Y)
def rmax(a,b,r):return np.minimum(np.maximum(a,b),-r)+np.hypot(np.maximum(a+r,0),np.maximum(b+r,0))
def seg2(a,b,ra,rb):
    bx,by=b[0]-a[0],b[1]-a[1];h=np.clip(((AX-a[0])*bx+(Y-a[1])*by)/(bx*bx+by*by),0,1);return np.hypot(AX-a[0]-bx*h,Y-a[1]-by*h)-(ra+(rb-ra)*h),h
def arm(a,b,ra,rb,z0,z1,ta,tb,r=4):
    d,h=seg2(a,b,ra,rb);z=z0+(z1-z0)*h;t=ta+(tb-ta)*h;return rmax(d,np.abs(Z-z)-t,r)
def pod(x,y,z,r=16.5,h=8):return rmax(np.hypot(AX-x,Y-y)-r,np.abs(Z-z)-h,4)
def blade(x,y,z0,z1,dx,dy,w,t,w2):   # flat leg, long in y
    h=np.clip((z0-Z)/(z0-z1),0,1);cx=x+dx*h;cy=y+dy*h;ww=w+(w2-w)*h
    q=np.hypot((AX-cx)/t,(Y-cy)/ww);return np.maximum((q-1)*t*.9,np.maximum(Z-z0,z1-Z))
def props(M,z,blades=True):
    o=[]
    for i,(x,y) in enumerate(M):
        o+=[cyl(x,y,z-17,z-1,13.6,(.16,.17,.19)),cyl(x,y,z-5,z-3.6,13.8,AM,1,.2)]+prop(x,y,z+3,1 if i in(0,3) else -1,(.13,.14,.16),i*.9+.5)
    return o
def sideband(d,z,w,dep=.9,y0=-200,y1=200):return np.maximum(d,-np.maximum(np.maximum(np.abs(Z-z)-w,-(d+dep)),np.maximum(y0-Y,Y-y1)))
def light(y,x,z,c=(1,.25,.1)):return cube((x,y,z),(1,4,.9),c)
D1=(.115,.125,.145);G1=(.70,.725,.76);W1=(.86,.87,.88)
def cam(y,z,r=8.5):return lens(y,z,r)
def P1():
    M=[(100,76),(-100,76),(100,-62),(-100,-62)]
    b=loft([(104,12,3,9),(99,20,3,15),(86,27,2,20),(62,32,0,25),(20,34,0,27),(-40,33.5,0,27),(-76,29,1,23),(-97,20,3,15),(-103,12,4,9)],3.0)
    # shoulder line: upper half narrower
    b=smax(b,(AX+.55*Z)-38.5,5)
    a=arm((24,52),(100,76),13,10,9,9,9,7.5);a=np.minimum(a,arm((24,-52),(100,-62),13,10,-4,-1,9.5,7.5))
    a=smin(a,np.minimum(pod(100,76,9,17,7.5),pod(100,-62,-1,17,7.5)),7)
    lg=np.minimum(blade(100,74,6,-40,3,-8,10,4.2,5),blade(100,-64,-4,-40,3,-6,10,4.2,5));a=smin(a,lg,5)
    a=np.maximum(a,-(AX-30));
    body=smin(b,np.maximum(a,AX-46),9);armo=np.maximum(a,44.6-AX)
    top=np.maximum(b-.5,np.maximum(-(Z-15.5-.0*Y),np.abs(Y+12)-78));top=smax(top,AX-(17+.03*(Y+90)),3)
    body=sideband(body,-4,.7);body=np.maximum(body,-np.maximum(np.maximum(np.abs(((Y+.5*Z+8)/7)%1-.5)*7-1.4,np.abs(Y+6)-18),np.maximum(np.abs(Z-5)-5,-(body+2))))
    L=[act(mesh(body),G1),act(mesh(armo),D1),act(mesh(top),D1),act(mesh(np.maximum(top-.4,np.abs(Y+86)-2)),AM)]
    L+=props(M[:2],34)+props(M[2:],24)+cam(98,3,9)
    return L
def P2():
    M=[(94,80),(-94,80),(94,-72),(-94,-72)]
    b=loft([(128,7,-2,5),(112,17,-1,11),(80,25,0,17),(30,27.5,0,19),(-50,27.5,0,19),(-96,23,1,15),(-122,14,3,9)],9)
    b=np.maximum(b,(AX*.8+np.abs(Z-1)*.75-26.5));b=np.maximum(b,(Z*.97+np.abs(Y+5)*.12-17.5))
    def am(y0,y1,z0,z1):
        d,h=seg2((14,y0),(94,y1),15,9);return np.maximum(np.maximum(d,np.abs(Z-(z0+(z1-z0)*h))-(8-1*h)),(d+np.abs(Z-(z0+(z1-z0)*h)))*.72-2.2)
    a=np.minimum(am(44,80,2,6),am(-40,-72,0,6))
    oc=lambda y:np.maximum(np.maximum(np.maximum(np.abs(AX-94),np.abs(Y-y)),(np.abs(AX-94)+np.abs(Y-y))*.72)-16.5,np.abs(Z-6)-7.5)
    a=np.minimum(a,np.minimum(oc(80),oc(-72)))
    def lg(y,s):
        h=np.clip(-Z/38,0,1);return np.maximum(np.maximum(np.abs(AX-96-4*h)-3.4,np.abs(Y-y+s*10*h)-(11-6*h)),np.maximum(Z-4,-38-Z))
    a=np.minimum(a,np.minimum(lg(80,1),lg(-72,-1)))
    body=np.minimum(b,np.maximum(a,AX-34));armo=np.maximum(a,34.8-AX)
    st=np.maximum(np.maximum(b-.5,np.abs(AX-.10*(Y+120)*.5-4)-1.3),np.maximum(8-Z,Y-70))
    L=[act(mesh(body),D1),act(mesh(armo),(.20,.215,.24)),act(mesh(st),AM)]
    L+=props(M,31)+cam(116,-1,7.5);return L
def P3():
    M=[(102,70),(-102,70),(102,-66),(-102,-66)]
    b=loft([(106,6,0,5),(101,17,0,13),(86,28,0,21),(55,35,0,26.5),(10,36.5,0,28),(-35,35,0,27),(-72,27,2,20),(-98,14,5,11),(-106,4,6,4)],2.35)
    a=arm((22,38),(102,70),15,10,5,10,10,7.5,7);a=np.minimum(a,arm((22,-36),(102,-66),15,10,3,10,10,7.5,7))
    a=smin(a,np.minimum(pod(102,70,10,17.5,8),pod(102,-66,10,17.5,8)),12)
    lg=np.minimum(blade(102,70,6,-38,5,-10,11,4.6,4.5),blade(102,-66,6,-38,5,8,11,4.6,4.5));a=smin(a,lg,9)
    body=smin(b,a,24);body=grooves(body,np.hypot(AX/22,(Y+12)/62)*22-22,.45,.9)if 0 else body
    vis=np.maximum(b-.6,np.maximum(58-Y-.9*np.abs(Z),-99));vis=smax(vis,np.abs(Z-1)-11,4)
    hatch=np.maximum(np.maximum(body-.45,rbx(AX,Y+22,17,44,14)),8-Z)
    L=[act(mesh(body),W1),act(mesh(vis),(.06,.065,.08),.9),act(mesh(hatch),(.80,.81,.825)),act(mesh(np.maximum(np.maximum(body-.8,np.abs(rbx(AX,Y+22,17,44,14))-.8),8-Z)),AM)]
    L+=props(M,35)+cam(100,0,8);return L
def rbx(x,y,hx,hy,r):
    qx=np.abs(x)-hx+r;qy=np.abs(y)-hy+r;return np.minimum(np.maximum(qx,qy),0)+np.hypot(np.maximum(qx,0),np.maximum(qy,0))-r
for n,f in(('1',P1),('2',P2),('3',P3)):
    L=f();c=(0,0,-2);shot(L,1200,760,(400,640,330),c,(0,0,1),25,f'/tmp/e{n}1.png');shot(L,520,520,(0,-1,900),c,(0,1,0),23,f'/tmp/e{n}2.png');shot(L,700,320,(900,0,40),c,(0,0,1),19,f'/tmp/e{n}3.png')
