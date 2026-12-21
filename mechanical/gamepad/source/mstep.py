"""triangle mesh -> STEP solid (faceted), via OCC sewing"""
import sys,numpy as np,trimesh,time
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace,BRepBuilderAPI_Sewing,BRepBuilderAPI_MakeSolid
from OCP.gp import gp_Pnt
from OCP.TopoDS import TopoDS
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.Interface import Interface_Static
from OCP.ShapeFix import ShapeFix_Solid
def tostep(m,fn,name):
    t=time.time();sw=BRepBuilderAPI_Sewing(1e-4)
    V=m.vertices;P=[gp_Pnt(*map(float,v)) for v in V]
    for a,b,c in m.faces:
        pg=BRepBuilderAPI_MakePolygon(P[a],P[b],P[c],True);f=BRepBuilderAPI_MakeFace(pg.Wire(),True)
        if f.IsDone():sw.Add(f.Face())
    sw.Perform();sh=TopoDS.Shell_s(sw.SewedShape());so=BRepBuilderAPI_MakeSolid(sh).Solid();fx=ShapeFix_Solid(so);fx.Perform();so=fx.Solid()
    Interface_Static.SetCVal_s('write.step.unit','MM');Interface_Static.SetCVal_s('write.step.product.name',name)
    w=STEPControl_Writer();w.Transfer(so,STEPControl_AsIs);w.Write(fn);return time.time()-t
if __name__=='__main__':
    m=trimesh.load(sys.argv[1]);print(len(m.faces));print(round(tostep(m,sys.argv[2],'x'),1),'s')
