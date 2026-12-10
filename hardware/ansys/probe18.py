# -*- coding: utf-8 -*-
# Probe #18: dipole with PEC sheet discs at the arm tips -> port sheet bonds sheet-to-sheet.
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
    proj.SaveAs(ANS + r"\probe18.aedt", True)
    proj.InsertDesign("HFSS", "p18", "DrivenTerminal", "")
    des = proj.SetActiveDesign("p18")
    ed = des.SetActiveEditor("3D Modeler")

    def attrs(nm, material, si):
        return ["NAME:Attributes", "Name:=", nm, "Flags:=", "", "Color:=", "(143 175 143)",
                "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
                "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
                "SolveInside:=", si, "IsMaterialEditable:=", True,
                "UseMaterialAppearance:=", False, "IsLightweight:=", False]

    gap = 0.005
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
    # PEC sheet discs exactly on the arm end faces
    for nm, xc in (("Disc1", -gap / 2), ("Disc2", gap / 2)):
        ed.CreateCircle(["NAME:CircleParameters", "IsCovered:=", True,
                         "XCenter:=", "%.6fm" % xc, "YCenter:=", "0m", "ZCenter:=", "0m",
                         "Radius:=", "%.6fm" % Rw, "WhichAxis:=", "X", "NumSegments:=", "0"],
                        attrs(nm, "\"vacuum\"", True))
    ed.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True,
                        "XStart:=", "%.6fm" % (-gap / 2), "YStart:=", "0m",
                        "ZStart:=", "%.6fm" % (-Rw), "Width:=", "%.6fm" % (2 * Rw),
                        "Height:=", "%.6fm" % gap, "WhichAxis:=", "Y"],
                       attrs("PortSheet", "\"vacuum\"", True))
    ed.CreateBox(["NAME:BoxParameters", "XPosition:=", "-0.7m", "YPosition:=", "-0.45m",
                  "ZPosition:=", "-0.45m", "XSize:=", "1.4m", "YSize:=", "0.9m",
                  "ZSize:=", "0.9m"], attrs("AirBox", "\"vacuum\"", True))
    bnd = des.GetModule("BoundarySetup")
    bnd.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])
    bnd.AssignPerfectE(["NAME:DiscPE", "Objects:=", ["Disc1", "Disc2"], "Faces:=", [],
                        "InfGroundPlane:=", False])
    fid = list(ed.GetFaceIDs("PortSheet"))[0]
    try:
        bnd.AutoIdentifyPorts(["NAME:Faces", fid], False,
                              ["NAME:ReferenceConductors", "Arm1"], "Port1", True)
        P("port OK exc=%r" % (list(bnd.GetExcitations()),))
    except Exception, e:
        P("port FAIL %r" % (str(e)[:160]))
    des.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:l1", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["Arm1", "Arm2"], "RestrictElem:=", False, "NumMaxElem:=", 200000,
         "RestrictLength:=", True, "MaxLength:=", "0.02m"])
    des.GetModule("AnalysisSetup").InsertSetup(
        "HfssDriven", ["NAME:Setup1", "SolveType:=", "Single", "Frequency:=", "144.7MHz",
                       "MaxDeltaS:=", 0.02, "MaximumPasses:=", 4, "MinimumPasses:=", 1,
                       "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 30,
                       "IsEnabled:=", True, "BasisOrder:=", 1, "DoLambdaRefine:=", True,
                       "DoMaterialLambda:=", True])
    proj.Save()
    try:
        des.Analyze("Setup1")
        rep = des.GetModule("ReportSetup")
        rep.CreateReport("Z", "Terminal Solution Data", "Rectangular Plot",
                         "Setup1 : LastAdaptive", ["Domain:=", "Sweep"],
                         ["Freq:=", ["144.7MHz"]],
                         ["X Component:=", "Freq",
                          "Y Component:=", ["re(Zt(PortSheet_T1,PortSheet_T1))",
                                            "im(Zt(PortSheet_T1,PortSheet_T1))"]], [])
        P("Z: %s" % str(rep.GetReportData("Z", True))[-320:])
    except Exception, e:
        P("analyze/report FAIL %r" % (str(e)[:200]))
    proj.Save()
    P("PROBE18 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
