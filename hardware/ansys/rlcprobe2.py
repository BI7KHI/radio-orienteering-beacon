# -*- coding: utf-8 -*-
# Probe #3: lumped RLC with UseResist/UseInduct/UseCap + RLC Type (per ANSYS example data model).
import sys

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    PROJ = ANS + r"\rlcprobe2.aedt"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)
    oProject = oDesktop.NewProject()
    oProject.SaveAs(PROJ, True)
    oProject.InsertDesign("HFSS", "rp2", "DrivenModal", "")
    oDesign = oProject.SetActiveDesign("rp2")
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

    def rlc(name, typekey, typeval):
        key = "CurrentLine:="
        val = ["NAME:CurrentLine", "Start:=", ["0m", "0m", "1.28m"],
               "End:=", ["0m", "0m", "1.32m"]]
        return oBound.AssignLumpedRLC(
            ["NAME:%s" % name, "Objects:=", ["CoilSheet"], "Faces:=", [],
             key, val, typekey, typeval,
             "UseResist:=", True, "Resistance:=", "1ohm",
             "UseInduct:=", True, "Inductance:=", "20uH",
             "UseCap:=", False, "Capacitance:=", "0pF"])

    run("M1 RLCType Series", lambda: rlc("M1", "RLCType:=", "Series"))
    run("M2 RLC Type Series", lambda: rlc("M2", "RLC Type:=", "Series"))
    run("M3 Type Series", lambda: rlc("M3", "Type:=", "Series"))
    run("M4 RLCType Parallel", lambda: rlc("M4", "RLCType:=", "Parallel"))

    def m5():
        key = "CurrentLine:="
        val = ["NAME:CurrentLine", "Start:=", ["0m", "0m", "1.28m"],
               "End:=", ["0m", "0m", "1.32m"]]
        return oBound.AssignLumpedRLC(
            ["NAME:M5", "Objects:=", ["CoilSheet"], "Faces:=", [], key, val,
             "RLCType:=", "Series", "UseResist:=", True, "Resistance:=", "1ohm",
             "UseInduct:=", True, "Inductance:=", "Lcoil", "UseCap:=", False])
    run("M5 var Lcoil", m5)

    P("bounds=%r" % (list(oBound.GetBoundaries()),))
    # try reading back the assignment properties
    def dump():
        try:
            P("getassign=%r" % (oBound.GetAssignment("M1"),))
        except Exception, e:
            P("GetAssignment fail %r" % (e,))
    dump()
    oProject.Save()
    P("RLC PROBE2 DONE")

try:
    main()
except Exception, e:
    P("MAIN FAIL %r" % (e,))
