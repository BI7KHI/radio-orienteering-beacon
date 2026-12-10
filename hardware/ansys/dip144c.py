# -*- coding: utf-8 -*-
# dip144c.aedt : half-wave dipole, differential 2-terminal lumped port (no ref conductor).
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
    proj.SaveAs(ANS + r"\dip144c.aedt", True)
    proj.InsertDesign("HFSS", "dipc", "DrivenTerminal", "")
    des = proj.SetActiveDesign("dipc")
    ed = des.SetActiveEditor("3D Modeler")

    def attrs(name, material, si):
        return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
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
    ed.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True,
                        "XStart:=", "%.6fm" % (-gap / 2), "YStart:=", "0m",
                        "ZStart:=", "%.6fm" % (-Rw), "Width:=", "%.6fm" % (2 * Rw),
                        "Height:=", "%.6fm" % gap, "WhichAxis:=", "Y"],
                       attrs("PortSheet", "\"vacuum\"", True))
    ed.CreateBox(["NAME:BoxParameters", "XPosition:=", "-0.9m", "YPosition:=", "-0.6m",
                  "ZPosition:=", "-0.6m", "XSize:=", "1.8m", "YSize:=", "1.2m",
                  "ZSize:=", "1.2m"], attrs("AirBox", "\"vacuum\"", True))
    P("bbox=%r" % (list(ed.GetModelBoundingBox()),))
    bnd = des.GetModule("BoundarySetup")
    bnd.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])
    fid = list(ed.GetFaceIDs("PortSheet"))[0]
    bnd.AutoIdentifyPorts(["NAME:Faces", fid], False, ["NAME:ReferenceConductors"], "Port1", True)
    P("exc=%r" % (list(bnd.GetExcitations()),))

    des.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:len_wire", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["Arm1", "Arm2"], "RestrictElem:=", False, "NumMaxElem:=", 200000,
         "RestrictLength:=", True, "MaxLength:=", "0.02m"])
    des.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:len_sheet", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["PortSheet"], "RestrictElem:=", False, "NumMaxElem:=", 200000,
         "RestrictLength:=", True, "MaxLength:=", "0.001m"])
    des.GetModule("AnalysisSetup").InsertSetup(
        "HfssDriven", ["NAME:Setup1", "SolveType:=", "Single", "Frequency:=", "144.7MHz",
                       "MaxDeltaS:=", 0.02, "MaximumPasses:=", 4, "MinimumPasses:=", 1,
                       "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 30,
                       "IsEnabled:=", True, "BasisOrder:=", 1, "DoLambdaRefine:=", True,
                       "DoMaterialLambda:=", True])
    des.GetModule("AnalysisSetup").InsertFrequencySweep(
        "Setup1", ["NAME:Sweep1", "IsEnabled:=", True, "RangeType:=", "LinearCount",
                   "RangeStart:=", "144.5MHz", "RangeEnd:=", "144.9MHz", "RangeCount:=", 3,
                   "Type:=", "Discrete", "SaveFields:=", False, "SaveRadFields:=", False,
                   "GenerateSurfaceCurrent:=", False])
    proj.Save()
    P("--- analyze ---")
    des.Analyze("Setup1")
    P("analyze OK")
    proj.Save()

    rep = des.GetModule("ReportSetup")

    def dump(label, exprs, rtype="Terminal Solution Data"):
        try:
            rep.CreateReport(label, rtype, "Rectangular Plot", "Setup1 : Sweep1",
                             ["Domain:=", "Sweep"], ["Freq:=", ["All"]],
                             ["X Component:=", "Freq", "Y Component:=", exprs], [])
            d = str(rep.GetReportData(label, True))
            f = open(ANS + r"\dipc_%s.txt" % label, "w")
            f.write(d)
            f.close()
            P("%s: %s" % (label, d[:600]))
        except Exception, e:
            P("%s FAIL %r" % (label, e))

    dump("Zt1", ["re(Zt(PortSheet_T1,PortSheet_T1))", "im(Zt(PortSheet_T1,PortSheet_T1))"])
    dump("Zt2", ["re(Zt(PortSheet_T2,PortSheet_T2))", "im(Zt(PortSheet_T2,PortSheet_T2))"])
    dump("Swr1", ["VSWRt(PortSheet_T1)"])
    dump("St11", ["St(PortSheet_T1,PortSheet_T1)"])
    proj.Save()
    P("DIP144C DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
