# -*- coding: utf-8 -*-
# dip144b.aedt : dipole with EXPLICIT terminal edge (AssignTerminal), 0.99 m, 5 mm gap.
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
    proj.SaveAs(ANS + r"\dip144b.aedt", True)
    proj.InsertDesign("HFSS", "dipb", "DrivenTerminal", "")
    des = proj.SetActiveDesign("dipb")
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
    # port sheet in plane y=0 : x from -gap/2 .. +gap/2, z from -Rw .. +Rw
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
    bnd.AssignPerfectE(["NAME:ArmPEC", "Objects:=", ["Arm1", "Arm2"], "Faces:=", [],
                        "InfGroundPlane:=", False])

    # 1) create the lumped port (terminal type, no integration line needed in DrivenTerminal)
    ok = False
    try:
        bnd.AssignLumpedPort(["NAME:Port1", "Objects:=", ["PortSheet"], "TerminalIDList:=", [],
                              "FullResistance:=", "50ohm", "FullReactance:=", "0ohm"])
        P("AssignLumpedPort terminal OK")
        ok = True
    except Exception, e:
        P("AssignLumpedPort fail %r" % (e,))
    if not ok:
        fid = list(ed.GetFaceIDs("PortSheet"))[0]
        bnd.AutoIdentifyPorts(["NAME:Faces", fid], False,
                              ["NAME:ReferenceConductors", "Arm1"], "Port1", True)
        P("fell back to AutoIdentifyPorts")

    # 2) explicit terminal on the edge where the sheet meets Arm2 (x=+gap/2, y=0, z=0)
    pid = list(bnd.GetExcitations())
    P("exc after port=%r" % (pid,))
    try:
        e1 = ed.GetEdgeByPosition(["NAME:EdgeParameters", "BodyName:=", "PortSheet",
                                   "XPosition:=", "%.6fm" % (gap / 2), "YPosition:=", "0m",
                                   "ZPosition:=", "0m"])
        P("edge at Arm2 side id=%r" % (e1,))
        bnd.AssignTerminal(["NAME:T1", "Edges:=", [e1], "ParentBndID:=", pid[0],
                            "TerminalResistance:=", "50ohm"])
        P("AssignTerminal OK")
    except Exception, e:
        P("AssignTerminal fail %r" % (e,))
    P("exc final=%r bounds=%r" % (list(bnd.GetExcitations()), list(bnd.GetBoundaries())))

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
    tnames = [x for x in list(bnd.GetExcitations()) if x.endswith("_T1") or ":" in x]
    P("terminal candidates=%r" % (tnames,))

    def dump(label, exprs, rtype="Terminal Solution Data"):
        try:
            rep.CreateReport(label, rtype, "Rectangular Plot", "Setup1 : Sweep1",
                             ["Domain:=", "Sweep"], ["Freq:=", ["All"]],
                             ["X Component:=", "Freq", "Y Component:=", exprs], [])
            d = str(rep.GetReportData(label, True))
            P("%s: %s" % (label, d[:900]))
            f = open(ANS + r"\dipb_%s.txt" % label, "w")
            f.write(d)
            f.close()
        except Exception, e:
            P("%s FAIL %r" % (label, e))

    for tn in tnames:
        dump("Z_%s" % tn.replace(":", "_"),
             ["re(Zt(%s,%s))" % (tn, tn), "im(Zt(%s,%s))" % (tn, tn)])
        dump("V_%s" % tn.replace(":", "_"), ["VSWRt(%s)" % tn])

    # gain / efficiency categories
    for rtype in ["Fields", "Modal Solution Data"]:
        for ctx in (["Context:=", "3D"], []):
            try:
                c = rep.GetAllCategories(rtype, "Rectangular Plot", "Setup1 : LastAdaptive", ctx)
                P("cats %s %r -> %r" % (rtype, ctx, list(c)))
            except Exception, e:
                P("cats %s %r fail %r" % (rtype, ctx, e))
    proj.Save()
    P("DIP144B DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
