# -*- coding: utf-8 -*-
import sys
def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)
    proj = oDesktop.NewProject()
    proj.SaveAs(ANS + r"\geotest.aedt", True)
    proj.InsertDesign("HFSS", "gt", "DrivenModal", "")
    des = proj.SetActiveDesign("gt")
    ed = des.SetActiveEditor("3D Modeler")

    def attrs(name, material, si):
        return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
                "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
                "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
                "SolveInside:=", si, "IsMaterialEditable:=", True,
                "UseMaterialAppearance:=", False, "IsLightweight:=", False]

    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "-0.4975m", "YCenter:=", "0m",
                       "ZCenter:=", "0m", "Radius:=", "0.002m", "Height:=", "0.4925m",
                       "WhichAxis:=", "X", "NumSides:=", "0"], attrs("Ax", "\"pec\"", False))
    P("bbox of X cylinder (XCenter=-0.4975, H=0.4925): %r" % (list(ed.GetModelBoundingBox()),))
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0.005m", "YCenter:=", "0m",
                       "ZCenter:=", "0m", "Radius:=", "0.002m", "Height:=", "0.4925m",
                       "WhichAxis:=", "X", "NumSides:=", "0"], attrs("Bx", "\"pec\"", False))
    P("bbox after 2nd cylinder: %r" % (list(ed.GetModelBoundingBox()),))
    ed.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.005m",
                        "YStart:=", "0m", "ZStart:=", "-0.002m", "Width:=", "0.004m",
                        "Height:=", "0.010m", "WhichAxis:=", "Y"],
                       attrs("Px", "\"vacuum\"", True))
    vids = ed.GetVertexIDsFromObject("Px")
    P("port sheet verts=%r" % ([list(ed.GetVertexPosition(v)) for v in vids],))
    proj.Save()
    P("GEOTEST DONE")

try:
    main()
except Exception, e:
    P("MAIN FAIL %r" % (e,))
