# -*- coding: utf-8 -*-
# Probe #5: find working IntLine / CurrentLine coordinate syntax (port + RLC).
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
    proj.SaveAs(ANS + r"\probe5.aedt", True)
    proj.InsertDesign("HFSS", "p5", "DrivenModal", "")
    des = proj.SetActiveDesign("p5")
    ed = des.SetActiveEditor("3D Modeler")

    def attrs(name, material, si):
        return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
                "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
                "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
                "SolveInside:=", si, "IsMaterialEditable:=", True,
                "UseMaterialAppearance:=", False, "IsLightweight:=", False]

    ed.CreateCircle(["NAME:CircleParameters", "IsCovered:=", True, "XCenter:=", "0m",
                     "YCenter:=", "0m", "ZCenter:=", "0m", "Radius:=", "20.0m",
                     "WhichAxis:=", "Z", "NumSegments:=", "0"], attrs("Ground", "\"pec\"", False))
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                       "ZCenter:=", "0.30m", "Radius:=", "0.002m", "Height:=", "0.98m",
                       "WhichAxis:=", "Z", "NumSides:=", "0"],
                      attrs("W1", "\"pec\"", False))
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                       "ZCenter:=", "1.32m", "Radius:=", "0.002m", "Height:=", "6.98m",
                       "WhichAxis:=", "Z", "NumSides:=", "0"],
                      attrs("W2", "\"pec\"", False))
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
    bnd = des.GetModule("BoundarySetup")
    bnd.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])

    def port(name, start, end, extra=None):
        mode = ["NAME:Mode1", "ModeNum:=", 1, "UseIntLine:=", True,
                "IntLine:=", ["NAME:IntLine", "Start:=", start, "End:=", end],
                "AlignmentGroup:=", 0]
        if extra:
            mode = mode + extra
        return bnd.AssignLumpedPort(["NAME:%s" % name, "Objects:=", ["FeedSheet"],
                                     "NumberOfModes:=", 1, "DoDeembed:=", False,
                                     "RenormalizeAllTerminals:=", True,
                                     "Modes:=", ["NAME:Modes", "Mode:=", mode]])

    def run(label, fn):
        try:
            fn()
            P("OK   %s" % label)
            return True
        except Exception, e:
            P("fail %s" % label)
            return False

    run("Q1 unitless str", lambda: port("Q1", ["0", "0", "0"], ["0", "0", "0.3"]))
    run("Q2 float list", lambda: port("Q2", [0.0, 0.0, 0.0], [0.0, 0.0, 0.30]))
    run("Q3 csv str", lambda: port("Q3", "0, 0, 0", "0, 0, 0.3"))
    run("Q4 with CharImp", lambda: port("Q4", ["0", "0", "0"], ["0", "0", "0.3"],
                                        ["CharImp:=", "Zpi"]))
    run("Q5 no NAME:IntLine", lambda: bnd.AssignLumpedPort(
        ["NAME:Q5", "Objects:=", ["FeedSheet"], "NumberOfModes:=", 1, "DoDeembed:=", False,
         "Modes:=", ["NAME:Modes", "Mode:=", ["NAME:Mode1", "ModeNum:=", 1,
                     "UseIntLine:=", True,
                     "IntLine:=", ["Start:=", ["0", "0", "0"], "End:=", ["0", "0", "0.3"]],
                     "AlignmentGroup:=", 0]]]))
    run("Q6 UseIntLine str True", lambda: bnd.AssignLumpedPort(
        ["NAME:Q6", "Objects:=", ["FeedSheet"], "NumberOfModes:=", 1, "DoDeembed:=", False,
         "Modes:=", ["NAME:Modes", "Mode:=", ["NAME:Mode1", "ModeNum:=", 1,
                     "UseIntLine:=", "True",
                     "IntLine:=", ["NAME:IntLine", "Start:=", ["0", "0", "0"],
                                   "End:=", ["0", "0", "0.3"]],
                     "AlignmentGroup:=", 0]]]))

    P("exc=%r" % (list(bnd.GetExcitations()),))

    # RLC with same coordinate styles
    def rlc(name, start, end):
        return bnd.AssignLumpedRLC(
            ["NAME:%s" % name, "Objects:=", ["CoilSheet"], "Faces:=", [],
             "CurrentLine:=", ["NAME:CurrentLine", "Start:=", start, "End:=", end],
             "RLCType:=", "Series", "UseResist:=", True, "Resistance:=", "1ohm",
             "UseInduct:=", True, "Inductance:=", "20uH", "UseCap:=", False])
    run("R1 unitless", lambda: rlc("R1", ["0", "0", "1.28"], ["0", "0", "1.32"]))
    run("R2 floats", lambda: rlc("R2", [0.0, 0.0, 1.28], [0.0, 0.0, 1.32]))
    run("R3 csv", lambda: rlc("R3", "0, 0, 1.28", "0, 0, 1.32"))
    P("bounds=%r" % (list(bnd.GetBoundaries()),))
    proj.Save()
    P("PROBE5 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
