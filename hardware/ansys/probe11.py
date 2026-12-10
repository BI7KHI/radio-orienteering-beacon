# -*- coding: utf-8 -*-
# Probe #11: dipole terminal-port variants -> inspect terminal structure.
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
    proj.SaveAs(ANS + r"\probe11.aedt", True)
    proj.InsertDesign("HFSS", "p11", "DrivenTerminal", "")
    des = proj.SetActiveDesign("p11")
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
    bnd = des.GetModule("BoundarySetup")
    bnd.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])
    fid = list(ed.GetFaceIDs("PortSheet"))[0]

    variants = [
        ("A no-ref-list", lambda: bnd.AutoIdentifyPorts(["NAME:Faces", fid], False,
                                                        ["NAME:ReferenceConductors"], "P_A", True)),
        ("B ref-list-str", lambda: bnd.AutoIdentifyPorts(["NAME:Faces", fid], False,
                                                          ["NAME:ReferenceConductors", ["Arm1"]],
                                                          "P_B", True)),
        ("C ref-str", lambda: bnd.AutoIdentifyPorts(["NAME:Faces", fid], False,
                                                     ["NAME:ReferenceConductors", "Arm1"],
                                                     "P_C", True)),
    ]
    for lbl, fn in variants:
        try:
            fn()
            P("%s OK  exc=%r bounds=%r" % (lbl, list(bnd.GetExcitations()),
                                           list(bnd.GetBoundaries())))
            # clean up so next variant starts fresh
            for nm in list(bnd.GetBoundaries()):
                try:
                    bnd.DeleteBoundaries([nm])
                except Exception, e:
                    pass
        except Exception, e:
            P("%s FAIL %r" % (lbl, e))
    # leave variant C in place, then add explicit terminal for the other edge
    try:
        bnd.AutoIdentifyPorts(["NAME:Faces", fid], False,
                              ["NAME:ReferenceConductors", "Arm1"], "P_C", True)
        P("C rebuilt: exc=%r" % (list(bnd.GetExcitations()),))
        pid = list(bnd.GetExcitations())[0]
        e2 = ed.GetEdgeByPosition(["NAME:EdgeParameters", "BodyName:=", "PortSheet",
                                   "XPosition:=", "%.6fm" % (-gap / 2), "YPosition:=", "0m",
                                   "ZPosition:=", "0m"])
        P("left edge id=%r" % (e2,))
        bnd.AssignTerminal(["NAME:T_left", "Edges:=", [e2], "ParentBndID:=", pid,
                            "TerminalResistance:=", "50ohm"])
        P("AssignTerminal left OK; exc=%r" % (list(bnd.GetExcitations()),))
    except Exception, e:
        P("explicit terminal fail %r" % (e,))

    proj.Save()
    P("PROBE11 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
