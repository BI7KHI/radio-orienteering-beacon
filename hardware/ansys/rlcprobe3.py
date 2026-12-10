# -*- coding: utf-8 -*-
# Probe #4: lumped RLC with unitless (model-unit) current-line coordinates.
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
    proj.SaveAs(ANS + r"\rlcprobe3.aedt", True)
    proj.InsertDesign("HFSS", "rp3", "DrivenModal", "")
    des = proj.SetActiveDesign("rp3")
    ed = des.SetActiveEditor("3D Modeler")

    def attrs(name, material, si):
        return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
                "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
                "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
                "SolveInside:=", si, "IsMaterialEditable:=", True,
                "UseMaterialAppearance:=", False, "IsLightweight:=", False]

    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                       "ZCenter:=", "0.3m", "Radius:=", "0.002m", "Height:=", "0.98m",
                       "WhichAxis:=", "Z", "NumSides:=", "0"], attrs("W1", "\"pec\"", False))
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                       "ZCenter:=", "1.32m", "Radius:=", "0.002m", "Height:=", "6.98m",
                       "WhichAxis:=", "Z", "NumSides:=", "0"], attrs("W2", "\"pec\"", False))
    ed.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.002m",
                        "YStart:=", "0m", "ZStart:=", "1.28m", "Width:=", "0.04m",
                        "Height:=", "0.004m", "WhichAxis:=", "Y"],
                       attrs("CoilSheet", "\"vacuum\"", True))
    ed.CreateBox(["NAME:BoxParameters", "XPosition:=", "-25m", "YPosition:=", "-25m",
                  "ZPosition:=", "-2m", "XSize:=", "50m", "YSize:=", "50m",
                  "ZSize:=", "27m"], attrs("AirBox", "\"vacuum\"", True))
    bnd = des.GetModule("BoundarySetup")
    bnd.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])

    def run(label, fn):
        try:
            fn()
            P("OK   %s" % label)
        except Exception, e:
            P("fail %s" % label)

    def try_cl(name, start, end, extra):
        key = "CurrentLine:="
        val = ["NAME:CurrentLine", "Start:=", start, "End:=", end]
        return bnd.AssignLumpedRLC(["NAME:%s" % name, "Objects:=", ["CoilSheet"],
                                    "Faces:=", [], key, val] + extra)

    std = ["RLCType:=", "Series", "UseResist:=", True, "Resistance:=", "1ohm",
           "UseInduct:=", True, "Inductance:=", "20uH", "UseCap:=", False]
    run("N1 unitless str", lambda: try_cl("N1", ["0", "0", "1.28"], ["0", "0", "1.32"], std))
    run("N2 floats", lambda: try_cl("N2", [0.0, 0.0, 1.28], [0.0, 0.0, 1.32], std))
    run("N3 units str", lambda: try_cl("N3", ["0m", "0m", "1.28m"], ["0m", "0m", "1.32m"], std))
    run("N4 unitless+mm-as-m", lambda: try_cl("N4", ["0", "0", "1.28"], ["0", "0", "1.32"],
                                              ["UseResist:=", True, "Resistance:=", "1ohm",
                                               "UseInduct:=", True, "Inductance:=", "20uH",
                                               "UseCap:=", False]))
    def n5():
        key = "CurrentLine:="
        val = ["Start:=", ["0", "0", "1.28"], "End:=", ["0", "0", "1.32"]]
        return bnd.AssignLumpedRLC(["NAME:N5", "Objects:=", ["CoilSheet"], "Faces:=", [],
                                    key, val] + list(std))
    run("N5 no NAME:CurrentLine", n5)
    P("bounds=%r" % (list(bnd.GetBoundaries()),))
    proj.Save()
    P("PROBE4 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
