# -*- coding: utf-8 -*-
# Probe #6: last attempts at modal lumped-port intline, then Driven-Terminal fallback check.
import sys

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def mkgeom(des):
    ed = des.SetActiveEditor("3D Modeler")
    def attrs(name, material, si):
        return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
                "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=",
                "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
                "SolveInside:=", si, "IsMaterialEditable:=", True,
                "UseMaterialAppearance:=", False, "IsLightweight:=", False]
    ed.CreateCircle(["NAME:CircleParameters", "IsCovered:=", True, "XCenter:=", "0m",
                     "YCenter:=", "0m", "ZCenter:=", "0m", "Radius:=", "20.0m",
                     "WhichAxis:=", "Z", "NumSegments:=", "0"], attrs("Ground", "\"pec\"", False))
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                       "ZCenter:=", "0.30m", "Radius:=", "0.002m", "Height:=", "0.98m",
                       "WhichAxis:=", "Z", "NumSides:=", "0"], attrs("W1", "\"pec\"", False))
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                       "ZCenter:=", "1.32m", "Radius:=", "0.002m", "Height:=", "6.98m",
                       "WhichAxis:=", "Z", "NumSides:=", "0"], attrs("W2", "\"pec\"", False))
    ed.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.002m",
                        "YStart:=", "0m", "ZStart:=", "0m", "Width:=", "0.30m",
                        "Height:=", "0.004m", "WhichAxis:=", "Y"],
                       attrs("FeedSheet", "\"vacuum\"", True))
    ed.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.002m",
                        "YStart:=", "0m", "ZStart:=", "1.28m", "Width:=", "0.04m",
                        "Height:=", "0.004m", "WhichAxis:=", "Y"],
                       attrs("CoilSheet", "\"vacuum\"", True))
    ed.CreateBox(["NAME:BoxParameters", "XPosition:=", "-25m", "YPosition:=", "-25m",
                  "ZPosition:=", "-2m", "XSize:=", "50m", "YSize:=", "50m",
                  "ZSize:=", "27m"], attrs("AirBox", "\"vacuum\"", True))
    return ed

def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)
    proj = oDesktop.NewProject()
    proj.SaveAs(ANS + r"\probe6.aedt", True)

    # ---------- Driven Modal attempts ----------
    proj.InsertDesign("HFSS", "p6m", "DrivenModal", "")
    des = proj.SetActiveDesign("p6m")
    ed = mkgeom(des)
    bnd = des.GetModule("BoundarySetup")
    bnd.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])

    def run(label, fn):
        try:
            fn()
            P("OK   %s" % label)
            return True
        except Exception, e:
            P("fail %s" % label)
            return False

    def v1():  # NumModes instead of NumberOfModes
        return bnd.AssignLumpedPort(
            ["NAME:V1", "Objects:=", ["FeedSheet"], "NumModes:=", 1, "DoDeembed:=", False,
             "RenormalizeAllTerminals:=", True,
             "Modes:=", ["NAME:Modes", "Mode:=", ["NAME:Mode1", "ModeNum:=", 1,
                         "UseIntLine:=", True,
                         "IntLine:=", ["NAME:IntLine", "Start:=", ["0m", "0m", "0m"],
                                       "End:=", ["0m", "0m", "0.30m"]],
                         "AlignmentGroup:=", 0, "CharImp:=", "Zpi"]]])
    run("V1 NumModes", v1)

    def v2():  # top-level UseIntLine/IntLine with terminal-list style
        return bnd.AssignLumpedPort(
            ["NAME:V2", "Objects:=", ["FeedSheet"], "TerminalIDList:=", [],
             "FullResistance:=", "50ohm", "FullReactance:=", "0ohm",
             "UseIntLine:=", True,
             "IntLine:=", ["NAME:IntLine", "Start:=", ["0m", "0m", "0m"],
                           "End:=", ["0m", "0m", "0.30m"]]])
    run("V2 toplevel intline", v2)

    def v3():  # no UseIntLine key
        return bnd.AssignLumpedPort(
            ["NAME:V3", "Objects:=", ["FeedSheet"], "NumberOfModes:=", 1, "DoDeembed:=", False,
             "Modes:=", ["NAME:Modes", "Mode:=", ["NAME:Mode1", "ModeNum:=", 1,
                         "IntLine:=", ["NAME:IntLine", "Start:=", ["0m", "0m", "0m"],
                                       "End:=", ["0m", "0m", "0.30m"]],
                         "CharImp:=", "Zpi"]]])
    run("V3 no UseIntLine", v3)

    def v4():  # csv coordinates
        return bnd.AssignLumpedPort(
            ["NAME:V4", "Objects:=", ["FeedSheet"], "NumberOfModes:=", 1, "DoDeembed:=", False,
             "Modes:=", ["NAME:Modes", "Mode:=", ["NAME:Mode1", "ModeNum:=", 1,
                         "UseIntLine:=", True,
                         "IntLine:=", ["NAME:IntLine", "Start:=", "0m, 0m, 0m",
                                       "End:=", "0m, 0m, 0.30m"]]]])
    run("V4 csv", v4)

    # ---------- Driven Terminal fallback ----------
    proj.InsertDesign("HFSS", "p6t", "DrivenTerminal", "")
    des2 = proj.SetActiveDesign("p6t")
    ed2 = mkgeom(des2)
    bnd2 = des2.GetModule("BoundarySetup")
    bnd2.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])
    def tport():
        fid = list(ed2.GetFaceIDs("FeedSheet"))[0]
        return bnd2.AutoIdentifyPorts(["NAME:Faces", fid], False,
                                      ["NAME:ReferenceConductors", "Ground"], "Port1", True)
    run("T1 terminal autoidentify", tport)
    P("T exc=%r bounds=%r" % (list(bnd2.GetExcitations()), list(bnd2.GetBoundaries())))
    proj.Save()
    P("PROBE6 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
