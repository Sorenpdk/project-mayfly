import cadquery as cq,numpy as np,trimesh,math
def out(n,w,stl=True):
    if stl:cq.exporters.export(w,f'stl/{n}.stl',tolerance=.02,angularTolerance=.1);m=trimesh.load(f'stl/{n}.stl');print(n,m.extents.round(1),'closed',m.is_watertight,round(m.volume/1000,1),'cm3')
# heatsink. x right, y front, z up; origin above the board centre, z=0 is the underside of the circuit board
B=cq.Workplane('XY')
def box(x0,x1,y0,y1,z0,z1):return B.box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
yc=-1.3
h=box(-25,25,yc-29,yc+29,-5.2,-1.8).edges('|Z').fillet(2)
h=h.cut(box(-9.3,9.3,-16.5,20,-2.8,0)).cut(box(-25,25,-30.4,-16.5,-3.2,0)).cut(box(-5,10.5,18.6,30,-9,0))
h=h.cut(box(-12.6,9.3,18,28,-2.8,0))
for i in range(10):
    x=-22.2+i*(44.4/9);f=box(x-.6,x+.6,yc-27,yc+27,-14,-5.2)
    h=h.union(f)
h=h.cut(box(-5,10.5,18.6,30,-9,0))
for x,y in((-15.25,19.4),(15.25,19.4),(-15.25,-11.1),(15.25,-11.1)):
    h=h.cut(B.circle(3.2).extrude(-9).translate((x,y,-5.2)))          # room for the tool and head
    top=-3.2 if y<-12 else -1.8
    h=h.union(B.circle(3.4).extrude(5.2).translate((x,y,-5.2))).cut(B.circle(1.6).extrude(12).translate((x,y,-6)))
print('heatsink mass g',round(h.val().Volume()*2.7e-3,1),'solids',h.solids().size())
cq.exporters.export(h,'belly_heatsink.step');out('heatsink_dummy',h)
out('tube_dummy_x4',B.circle(8).extrude(61).intersect(box(-7.4,9,-9,9,0,61)).rotate((0,0,0),(0,1,0),-90))
m=B.circle(13.6).extrude(18).edges('>Z').chamfer(1).cut(B.circle(3.1).extrude(18));g=B.circle(15).circle(13.1).extrude(1.4).translate((0,0,12.5));out('motor_dummy_x4',m.cut(g))
out('pin_x4',B.circle(2.85).extrude(41.5))
out('lens_dummy',B.circle(7.4).extrude(9).faces('>Z').workplane().circle(5.5).cutBlind(-1.5))
def prop(d):
    p=B.circle(8).extrude(5)
    for k in range(3):
        a=[];c=[]
        for i in range(25):
            t=i/24;r=5+58.5*t;ch=(5+9*math.sin(math.pi*min(1,t*.95+.12))**.8)*(1-.6*t**6);an=-.22*t*t
            for s,l in((-.35,a),(.65,c)):
                u=s*ch;l.append((r*math.cos(an)-u*math.sin(an),d*(r*math.sin(an)+u*math.cos(an))))
        p=p.union(B.polyline(a+c[::-1]).close().extrude(1.8).rotate((0,0,0),(0,0,1),120*k))
    return p.cut(B.circle(3.05).extrude(9))
out('propeller_dummy_A_x2',prop(1));out('propeller_dummy_B_x2',prop(-1))
