# -*- coding: utf-8 -*-
# Probe #2 (restructured): AssignLumpedRLC property spelling; fallback AssignImpedance.
import sys

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    PROJ = ANS + r"\rlcprobe.aedt"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)
    oProject = oDesktop.NewProject()
    oProject.SaveAs(PROJ, True)
    oProject.InsertDesign("HFSS", "rp", "DrivenModal", "")
    oDesign = oProject.SetActiveDesign("rp")
    oEditor = oDesign.SetActiveEditor("3D Modeler")

    def attrs(name, material, si):
        return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
                "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
                "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
                "SolveInside:=", si, "IsMaterialEditable:=", True,
                "UseMaterialAppearance:=", False, "IsLightweight:=", False]

    oEditor.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                            "ZCenter:=", "0.3m", "Radius:=", "0.002m", "Height:=", "0.98m",
                            "WhichAxis:=", "Z", "NumSides:=", "0"],
                           attrs("W1", "\"pec\"", False))
    oEditor.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                            "ZCenter:=", "1.32m", "Radius:=", "0.002m", "Height:=", "6.98m",
                            "WhichAxis:=", "Z", "NumSides:=", "0"],
                           attrs("W2", "\"pec\"", False))
    oEditor.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.002m",
                             "YStart:=", "0m", "ZStart:=", "1.28m", "Width:=", "0.04m",
                             "Height:=", "0.004m", "WhichAxis:=", "Y"],
                            attrs("CoilSheet", "\"vacuum\"", True))
    oEditor.CreateBox(["NAME:BoxParameters", "XPosition:=", "-25m", "YPosition:=", "-25m",
                       "ZPosition:=", "-2m", "XSize:=", "50m", "YSize:=", "50m",
                       "ZSize:=", "27m"], attrs("AirBox", "\"vacuum\"", True))
    oBound = oDesign.GetModule("BoundarySetup")
    oBound.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])

    def run(label, fn):
        try:
            fn()
            P("OK   %s" % label)
        except Exception, e:
            P("fail %s" % label)

    def rlc(name, extra):
        key = "CurrentLine:="
        val = ["NAME:CurrentLine", "Start:=", ["0m", "0m", "1.28m"],
               "End:=", ["0m", "0m", "1.32m"]]
        return oBound.AssignLumpedRLC(["NAME:%s" % name, "Objects:=", ["CoilSheet"],
                                       "Faces:=", [], key, val] + extra)

    run("K1 ind-only", lambda: rlc("K1", ["Inductance:=", "20uH"]))
    run("K2 R-only", lambda: rlc("K2", ["Resistance:=", "1ohm"]))
    run("K3 RLC 0pF", lambda: rlc("K3", ["Resistance:=", "1ohm", "Inductance:=", "20uH",
                                          "Capacitance:=", "0pF"]))
    run("K4 RLC Series", lambda: rlc("K4", ["Resistance:=", "1ohm", "Inductance:=", "20uH",
                                             "Capacitance:=", "0pF", "RLCType:=", "Series"]))
    run("K5 RLC Serial", lambda: rlc("K5", ["Resistance:=", "1ohm", "Inductance:=", "20uH",
                                             "Capacitance:=", "0pF", "RLCType:=", "Serial"]))
    run("K6 UseResistance", lambda: rlc("K6", ["UseResistance:=", True,
                                                "Resistance:=", "1ohm",
                                                "UseInductance:=", True,
                                                "Inductance:=", "20uH",
                                                "UseCapacitance:=", False,
                                                "Capacitance:=", "0pF"]))

    def k7():
        key = "CurrentLine:="
        val = ["NAME:CurrentLine", "Start:=", ["0m", "0m", "1.28m"],
               "End:=", ["0m", "0m", "1.32m"]]
        return oBound.AssignLumpedRLC(["NAME:K7", "Objects:=", ["CoilSheet"], "Faces:=", [],
                                       "Resistance:=", "1ohm", "Inductance:=", "20uH",
                                       "Capacitance:=", "0pF", key, val])
    run("K7 values first", k7)

    def k11():
        return oBound.AssignLumpedRLC(["NAME:K11", "Objects:=", ["CoilSheet"], "Faces:=", [],
                                       "Resistance:=", "1ohm", "Inductance:=", "20uH",
                                       "Capacitance:=", "0pF"])
    run("K11 no currentline", k11)

    def imp(name, extra):
        return oBound.AssignImpedance(["NAME:%s" % name, "Objects:=", ["CoilSheet"],
                                       "Faces:=", []] + extra)
    run("Z1 R+X", lambda: imp("Z1", ["Resistance:=", "0.1ohm", "Reactance:=", "44.6ohm"]))
    run("Z2 internal", lambda: imp("Z2", ["IsInternal:=", True, "Resistance:=", "0.1ohm",
                                           "Reactance:=", "44.6ohm"]))

    P("bounds=%r" % (list(oBound.GetBoundaries()),))
    oProject.Save()
    P("RLC PROBE DONE")

try:
    main()
except Exception, e:
    P("MAIN FAIL %r" % (e,))
