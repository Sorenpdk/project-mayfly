from asm import *
import sys
D='/mnt/user-data/outputs/project-mayfly/mechanical/airframe/'
C=dict(grey=(178,185,194),dark=(38,40,46),black=(14,15,18),al=(205,202,192),bat=(40,90,170),motor=(60,62,68),lens=(25,40,80),prop=(45,47,52),tube=(25,25,27),org=(240,140,30),steel=(150,150,155),green=(25,100,62))
def mat(r):return trimesh.visual.material.PBRMaterial(baseColorFactor=[v/255 for v in r]+[1.],metallicFactor=0.,roughnessFactor=.55,doubleSided=True)
def colour(n):
    if n.startswith('upper') or n.startswith('clamp'):return 'grey'
    if n=='visor':return 'black'
    if n.endswith('_board'):return 'green'
    for a,b in(('heat','al'),('bat','bat') ,('motor','motor'),('prop','prop'),('lens','lens'),('plug','org'),('camera_plate','org'),('camera','steel'),('tube','tube')):
        if n.startswith(a) and n!='battery_hatch':return b
    return 'dark'
def boardmeshes(n):
    s=board(n);g={}
    for k in s.graph.nodes_geometry:
        X,q=s.graph[k];m=s.geometry[q];c=tuple(int(v) for v in np.atleast_1d(np.array(getattr(m.visual,'main_color',None) if not hasattr(m.visual,'material') else m.visual.material.main_color))[:3])
        g.setdefault(c,[]).append(trimesh.Trimesh(trimesh.transform_points(m.vertices,X),m.faces,process=False))
    return [(c,trimesh.util.concatenate(v)) for c,v in g.items()]
def offs(n):
    s=-1 if 'left' in n else 1;r='rear' in n
    if n.startswith('upper'):return (0,-14 if r else 14,75)
    if n=='battery_hatch':return (0,18,-60)
    if n=='belly_rear':return (0,-14,-60)
    if n=='visor' :return (0,75,30)
    if n=='lens':return (0,95,0)
    if n.startswith('camera'):return (0,55,0)
    if n=='video_board':return (0,18,45)
    if n=='gps_board':return (0,-14,52)
    if n=='heatsink':return (0,-14,-28)
    if n=='mb':return (0,-14,0)
    if n=='fc':return (0,-14,28)
    if n.startswith('clamp'):return (s*18,0,-40)
    if n.startswith(('tube','plug_body')):return (s*40,-12 if r else 12,0)
    if n.startswith(('arm','plug_motor')):return (s*90,-28 if r else 28,0)
    if n.startswith('motor'):return (s*90,-28 if r else 28,30)
    if n.startswith('prop'):return (s*90,-28 if r else 28,50)
    return (0,0,0)
def scene(e):
    S=trimesh.Scene();Q=R(-np.pi/2,[1,0,0])
    def add(n,m,c,key):
        m=m.copy();m.apply_translation(np.array(offs(key))*e)
        if len(m.faces)>60000 and key not in('mb','fc'):m=m.simplify_quadric_decimation(face_count=45000)
        m=trimesh.graph.smooth_shade(m,angle=np.radians(35)) if key not in('mb','fc') else m
        m.visual=trimesh.visual.TextureVisuals(material=mat(c));m.apply_transform(np.diag([.001,.001,.001,1]));m.apply_transform(Q);S.add_geometry(m,node_name=n,geom_name=n)
    for n,m in parts().items():add(n,m,C[colour(n)],n)
    for b,t in(('mb','motor_board'),('fc','flight_controller')):
        for i,(c,m) in enumerate(boardmeshes(b)):add(f'{t}_{i}',m,c,b)
    return S
for e,f in((0,'mayfly_v4_assembled.glb'),(1,'mayfly_v4_open.glb')):
    S=scene(e);S.export(D+f);print(f,round(os.path.getsize(D+f)/1e6,1),'MB',len(S.geometry),(S.extents*1000).round())
