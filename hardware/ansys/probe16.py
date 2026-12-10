# -*- coding: utf-8 -*-
# Probe #16: port sheet overlapping the conductors (overlap imprint) - dipole.
import sys

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def build(proj, name, ovl, gap):
    proj.InsertDesign("HFSS", name, "DrivenTerminal", "")
    des = proj.SetActiveDesign(name)
    ed = des.SetActiveEditor("3D Modeler")

    def attrs(nm, material, si):
        return ["NAME:Attributes", "Name:=", nm, "Flags:=", "", "Color:=", "(143 175 143)",
                "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
                "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
                "SolveInside:=", si, "IsMaterialEditable:=", True,
                "UseMaterialAppearance:=", False, "IsLightweight:=", False]

    Larm = (0.99 - gap) / 2.0
    Rw = 0.002
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "%.6fm" % (-gap / 2 - Larm),
                       "YCenter:=", "0m", "ZCenter:=", "0m", "Radius:=", "%.6fm" % Rw,
                       "Height:=", "%.6fm" % Larm, "WhichAxis:=", "X", "NumSides:=", "0"],
                      attrs("Arm1", "\"pec\"", False))
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "%.6fm" % (gap / 2),
                       "YCenter:=", "0m", "ZCenter:=", "0m", "Radius:=", "%.6fm" % Rw,
                       "Height:=", "%.6fm" % Larm, "WhichAxis:=", "X", "NumSides:=", "0"],
                      attrs("Arm2", "\"pec\"", False))
    x0 = -gap / 2 - ovl
    w = gap + 2 * ovl
    ed.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True,
                        "XStart:=", "%.6fm" % x0, "YStart:=", "0m",
                        "ZStart:=", "%.6fm" % (-Rw), "Width:=", "%.6fm" % (2 * Rw),
                        "Height:=", "%.6fm" % w, "WhichAxis:=", "Y"],
                       attrs("PortSheet", "\"vacuum\"", True))
    ed.CreateBox(["NAME:BoxParameters", "XPosition:=", "-0.7m", "YPosition:=", "-0.45m",
                  "ZPosition:=", "-0.45m", "XSize:=", "1.4m", "YSize:=", "0.9m",
                  "ZSize:=", "0.9m"], attrs("AirBox", "\"vacuum\"", True))
    bnd = des.GetModule("BoundarySetup")
    bnd.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])
    fid = list(ed.GetFaceIDs("PortSheet"))[0]
    bnd.AutoIdentifyPorts(["NAME:Faces", fid], False, ["NAME:ReferenceConductors", "Arm1"],
                          "Port1", True)
    des.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:l1", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["Arm1", "Arm2"], "RestrictElem:=", False, "NumMaxElem:=", 200000,
         "RestrictLength:=", True, "MaxLength:=", "0.01m"])
    des.GetModule("AnalysisSetup").InsertSetup(
        "HfssDriven", ["NAME:Setup1", "SolveType:=", "Single", "Frequency:=", "144.7MHz",
                       "MaxDeltaS:=", 0.02, "MaximumPasses:=", 3, "MinimumPasses:=", 1,
                       "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 30,
                       "IsEnabled:=", True, "BasisOrder:=", 1, "DoLambdaRefine:=", True,
                       "DoMaterialLambda:=", True])
    proj.Save()
    return des

def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)
    proj = oDesktop.NewProject()
    proj.SaveAs(ANS + r"\probe16.aedt", True)
    for name, ovl in [("ovl05", 0.0005), ("ovl15", 0.0015)]:
        try:
            des = build(proj, name, ovl, 0.005)
            des.Analyze("Setup1")
            rep = des.GetModule("ReportSetup")
            rep.CreateReport("Z", "Terminal Solution Data", "Rectangular Plot",
                             "Setup1 : LastAdaptive", ["Domain:=", "Sweep"],
                             ["Freq:=", ["144.7MHz"]],
                             ["X Component:=", "Freq",
                              "Y Component:=", ["re(Zt(PortSheet_T1,PortSheet_T1))",
                                                "im(Zt(PortSheet_T1,PortSheet_T1))"]], [])
            d = str(rep.GetReportData("Z", True))
            P("%s OK %s" % (name, d[-200:]))
        except Exception, e:
            P("%s FAIL %r" % (name, str(e)[:200]))
        proj.Save()
    P("PROBE16 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
