# -*- coding: utf-8 -*-
# Probe #17: dipole - lumped port via Faces + explicit AssignTerminal; and default mesh test.
import sys

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def mk(proj, name, use_face_port, do_mesh):
    proj.InsertDesign("HFSS", name, "DrivenTerminal", "")
    des = proj.SetActiveDesign(name)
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
    fid = list(ed.GetFaceIDs("PortSheet"))[0]
    if use_face_port:
        try:
            bnd.AssignLumpedPort(["NAME:Port1", "Faces:=", [fid], "Objects:=", [],
                                  "TerminalIDList:=", [], "FullResistance:=", "50ohm",
                                  "FullReactance:=", "0ohm"])
            P("%s port(Faces) OK exc=%r" % (name, list(bnd.GetExcitations())))
        except Exception, e:
            P("%s port(Faces) FAIL %r" % (name, str(e)[:160]))
        try:
            e1 = ed.GetEdgeByPosition(["NAME:EdgeParameters", "BodyName:=", "PortSheet",
                                       "XPosition:=", "%.6fm" % (gap / 2),
                                       "YPosition:=", "0m", "ZPosition:=", "0m"])
            ex = list(bnd.GetExcitations())
            P("%s edge=%r exc=%r" % (name, e1, ex))
            if ex:
                bnd.AssignTerminal(["NAME:T1", "Edges:=", [e1], "ParentBndID:=", ex[0],
                                    "TerminalResistance:=", "50ohm"])
                P("%s AssignTerminal OK exc=%r" % (name, list(bnd.GetExcitations())))
        except Exception, e:
            P("%s AssignTerminal FAIL %r" % (name, str(e)[:160]))
    else:
        bnd.AutoIdentifyPorts(["NAME:Faces", fid], False,
                              ["NAME:ReferenceConductors", "Arm1"], "Port1", True)
    if do_mesh:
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
    return des

def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)
    proj = oDesktop.NewProject()
    proj.SaveAs(ANS + r"\probe17.aedt", True)
    for name, use_face_port, do_mesh in [("faceport", True, False), ("defmesh", False, False)]:
        try:
            des = mk(proj, name, use_face_port, do_mesh)
            des.Analyze("Setup1")
            rep = des.GetModule("ReportSetup")
            rep.CreateReport("Z", "Terminal Solution Data", "Rectangular Plot",
                             "Setup1 : LastAdaptive", ["Domain:=", "Sweep"],
                             ["Freq:=", ["144.7MHz"]],
                             ["X Component:=", "Freq",
                              "Y Component:=", ["re(Zt(PortSheet_T1,PortSheet_T1))",
                                                "im(Zt(PortSheet_T1,PortSheet_T1))"]], [])
            d = str(rep.GetReportData("Z", True))
            P("%s OK %s" % (name, d[-190:]))
        except Exception, e:
            P("%s FAIL %r" % (name, str(e)[:200]))
        proj.Save()
    P("PROBE17 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
