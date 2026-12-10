# -*- coding: utf-8 -*-
# Probe #14: dipole port variants - find one that yields a physical Zin (~70 ohm).
import sys

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def build(proj, name, perfecte, ref, wfrac, gap):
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
    hw = Rw * wfrac
    ed.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True,
                        "XStart:=", "%.6fm" % (-gap / 2), "YStart:=", "0m",
                        "ZStart:=", "%.6fm" % (-hw), "Width:=", "%.6fm" % (2 * hw),
                        "Height:=", "%.6fm" % gap, "WhichAxis:=", "Y"],
                       attrs("PortSheet", "\"vacuum\"", True))
    ed.CreateBox(["NAME:BoxParameters", "XPosition:=", "-0.7m", "YPosition:=", "-0.45m",
                  "ZPosition:=", "-0.45m", "XSize:=", "1.4m", "YSize:=", "0.9m",
                  "ZSize:=", "0.9m"], attrs("AirBox", "\"vacuum\"", True))
    bnd = des.GetModule("BoundarySetup")
    bnd.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])
    if perfecte:
        bnd.AssignPerfectE(["NAME:ArmPE", "Objects:=", ["Arm1", "Arm2"], "Faces:=", [],
                            "InfGroundPlane:=", False])
    fid = list(ed.GetFaceIDs("PortSheet"))[0]
    bnd.AutoIdentifyPorts(["NAME:Faces", fid], False, ["NAME:ReferenceConductors", ref],
                          "Port1", True)
    des.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:l1", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["Arm1", "Arm2"], "RestrictElem:=", False, "NumMaxElem:=", 200000,
         "RestrictLength:=", True, "MaxLength:=", "0.02m"])
    des.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:l2", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["PortSheet"], "RestrictElem:=", False, "NumMaxElem:=", 200000,
         "RestrictLength:=", True, "MaxLength:=", "0.001m"])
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
    proj.SaveAs(ANS + r"\probe14.aedt", True)

    variants = [
        ("v1_pe_refA1_w100", True, "Arm1", 1.0, 0.005),
        ("v2_nope_refA2_w100", False, "Arm2", 1.0, 0.005),
        ("v3_nope_refA1_w90", False, "Arm1", 0.9, 0.005),
        ("v4_nope_refA1_gap2", False, "Arm1", 1.0, 0.002),
    ]
    for name, pe, ref, wf, gap in variants:
        try:
            des = build(proj, name, pe, ref, wf, gap)
            des.Analyze("Setup1")
            rep = des.GetModule("ReportSetup")
            nm = "Z_" + name
            rep.CreateReport(nm, "Terminal Solution Data", "Rectangular Plot",
                             "Setup1 : LastAdaptive", ["Domain:=", "Sweep"],
                             ["Freq:=", ["144.7MHz"]],
                             ["X Component:=", "Freq",
                              "Y Component:=", ["re(Zt(PortSheet_T1,PortSheet_T1))",
                                                "im(Zt(PortSheet_T1,PortSheet_T1))"]], [])
            d = str(rep.GetReportData(nm, True))
            P("%s OK %s" % (name, d[-260:]))
        except Exception, e:
            P("%s FAIL %r" % (name, str(e)[:200]))
        proj.Save()
    P("PROBE14 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
