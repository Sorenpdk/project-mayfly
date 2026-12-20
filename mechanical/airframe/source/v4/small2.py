import cadquery as cq,numpy as np,trimesh,math
def out(n,w,stl=True):
    if stl:cq.exporters.export(w,f'stl/{n}.stl',tolerance=.02,angularTolerance=.1);m=trimesh.load(f'stl/{n}.stl');print(n,m.extents.round(1),'closed',m.is_watertight,round(m.volume/1000,1),'cm3')

B=cq.Workplane('XY')
def box(x0,x1,y0,y1,z0,z1):return B.box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
yc=-1.3
B_=-4.4        # underside of the base, was -5.2
LAND=-1.65     # side areas under the MOSFETs: 0.77 mm to their tops, for a 1.0 mm pad
h=box(-25,25,yc-29,yc+29,B_,LAND).edges('|Z').fillet(2)
h=h.cut(box(-9.3,9.3,-16.5,20,-2.8,0)).cut(box(-25,25,-30.4,-14.9,-3.2,0)).cut(box(-5,10.5,18.6,30,-9,0)).cut(box(-12.6,9.3,18,28,-2.8,0))
for i in range(9):
    x=-22.2+i*(44.4/8);h=h.union(box(x-.5,x+.5,yc-27,yc+27,-14,B_))
h=h.cut(box(-5,10.5,18.6,30,-15,0))
for x,y in((-15.25,19.4),(15.25,19.4),(-15.25,-11.1),(15.25,-11.1)):
    h=h.cut(B.circle(3.2).extrude(-11).translate((x,y,B_)))
    h=h.union(B.circle(2.9).extrude(-B_).translate((x,y,B_)))     # posts reach the board and set the gap
    h=h.cut(B.circle(1.6).extrude(12).translate((x,y,-6)))
for sx in(-1,1):
    for y in(-18.5,16.5):h=h.union(B.circle(3.7).extrude(3.4).translate((sx*27.4,y,-5.2))).union(box(min(sx*24,sx*27.4),max(sx*24,sx*27.4),y-3.7,y+3.7,-5.2,-1.8)).cut(B.circle(1.25).extrude(9).translate((sx*27.4,y,-7)))
print('heatsink mass g',round(h.val().Volume()*2.7e-3,1),'solids',h.solids().size())
cq.exporters.export(h,'belly_heatsink.step');out('heatsink_dummy',h)
out('tube_dummy_front_x2',B.circle(8).circle(7).extrude(64.5));out('tube_dummy_rear_x2',B.circle(8).circle(7).extrude(61.3))
# plugs inside the tube: hold the inserts, leave the top half free for the wires. Printed on the flat side
def plug(L,hs):
    p=B.circle(6.85).extrude(L).intersect(box(-7,-.4,-7,7,0,L))          # flat side faces up in the drone (-x = down here)
    for z in hs:p=p.cut(cq.Workplane('YZ').center(0,z).circle(2.05).extrude(20).translate((-10,0,0)))
    return p.rotate((0,0,0),(0,1,0),-90)
out('plug_body_end_x4',plug(13,(6.5,)));out('plug_motor_end_x4',plug(26,(6,20)))
# drill jig for the carbon tubes: closed end = body end of the tube
j=box(-11,11,-11,11,0,68).edges('|Z').chamfer(2).cut(B.circle(8.12).extrude(70).translate((0,0,3)))
for z in(13,35,49):j=j.cut(cq.Workplane('YZ').center(0,z+3).circle(1.6).extrude(-20))
for z,s in((60.5,0),(57.3,0)):pass
j=j.cut(cq.Workplane('YZ').center(0,60.5+3).circle(1.1).extrude(20)).cut(cq.Workplane('YZ').center(0,57.3+3).circle(1.1).extrude(20))
out('drill_jig',j)
c=box(-18,18,-15,12,0,3).edges('|Z').chamfer(5).cut(box(-8,8,-9,7,0,3))
for x in(-10.5,10.5):
    for y in(-6.25,6.25):c=c.cut(B.center(x,y-1).slot2D(5,2.2,90).extrude(3))
out('camera_plate',c)
m=B.circle(14).extrude(18.6).edges('>Z').chamfer(1.2).union(B.circle(2.45).extrude(31.6))
for x in(-8,8):
    for y in(-8,8):m=m.cut(B.center(x,y).circle(1.3).extrude(6))
m=m.cut(B.circle(14.5).circle(13.4).extrude(1.2).translate((0,0,12.5)));out('motor_dummy_x4',m)
def prop(d):
    p=B.circle(8).extrude(5)
    for k in range(3):
        a=[];e=[]
        for i in range(25):
            t=i/24;r=5+58.5*t;ch=(5+9*math.sin(math.pi*min(1,t*.95+.12))**.8)*(1-.6*t**6);an=-.22*t*t
            for s,l in((-.35,a),(.65,e)):
                u=s*ch;l.append((r*math.cos(an)-u*math.sin(an),d*(r*math.sin(an)+u*math.cos(an))))
        p=p.union(B.polyline(a+e[::-1]).close().extrude(1.8).rotate((0,0,0),(0,0,1),120*k))
    return p.cut(B.circle(2.6).extrude(9))
out('propeller_dummy_A_x2',prop(1));out('propeller_dummy_B_x2',prop(-1))
def brd(L,W,hs,bl):
    p=box(-W/2,W/2,-L/2,L/2,0,1.6)
    for x,y in hs:p=p.cut(B.center(x,y).circle(2).extrude(2))
    for q in bl:p=p.union(box(*q,1.6,q[4] if len(q)>4 else 4) if 0 else box(q[0],q[1],q[2],q[3],1.6,1.6+q[4]))
    return p
out('motor_board_dummy',brd(53.4,45.1,[(sx*15.25,y) for sx in(-1,1) for y in(19.4,-11.1)],[(-9.2,3.6,20.5,26.2,4.2)]))
out('flight_controller_dummy',brd(45,45,[(a*15.25,b*15.25) for a in(-1,1) for b in(-1,1)],[]))
out('lens_dummy',B.circle(7.0).extrude(9).faces('>Z').workplane().circle(5.0).cutBlind(-1.5))

def pcb(L_,W_,hx,hy,bl):
    p=box(-W_/2,W_/2,-L_/2,L_/2,0,1.6).edges('|Z').fillet(2).cut(B.rect(2*hx,2*hy,forConstruction=True).vertices().circle(1.1).extrude(2))
    for x0,x1,y0,y1,h in bl:p=p.union(box(x0,x1,y0,y1,1.6,1.6+h))
    return p
out('video_board_dummy',pcb(34,44,19,14,[(-16,2,-12,13.5,3.2)]));out('gps_board_dummy',pcb(30,30,12.5,12.5,[(-9,9,-9,9,4)]))
for n,(L_,W_,hx,hy) in dict(video_board_outline=(34,44,19,14),gps_board_outline=(30,30,12.5,12.5)).items():
    sk=cq.Workplane('XY').rect(W_,L_).extrude(1).edges('|Z').fillet(2).faces('<Z').workplane(invert=True).rect(2*hx,2*hy,forConstruction=True).vertices().hole(2.2)
    cq.exporters.exportDXF(sk.section(.5),n+'.dxf')
