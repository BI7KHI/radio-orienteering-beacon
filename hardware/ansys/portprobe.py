# -*- coding: utf-8 -*-
# Probe correct AssignLumpedPort / AssignLumpedRLC property formats on a real port geometry.
import sys, traceback
ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
PROJ = ANS + r"\portprobe.aedt"

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

oDesktop = globals().get("oDesktop")
oDesktop.ClearMessages("", "", 2)
oProject = oDesktop.NewProject()
oProject.SaveAs(PROJ, True)
oProject.InsertDesign("HFSS", "pp", "DrivenModal", "")
oDesign = oProject.SetActiveDesign("pp")
oEditor = oDesign.SetActiveEditor("3D Modeler")

def attrs(name, material, si):
    return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
            "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
            "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
            "SolveInside:=", si, "IsMaterialEditable:=", True,
            "UseMaterialAppearance:=", False, "IsLightweight:=", False]

def mk():
    oEditor.CreateCircle(["NAME:CircleParameters", "IsCovered:=", True, "XCenter:=", "0m",
                          "YCenter:=", "0m", "ZCenter:=", "0m", "Radius:=", "20.0m",
                          "WhichAxis:=", "Z", "NumSegments:=", "0"], attrs("Ground", "\"pec\"", False))
    oEditor.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                            "ZCenter:=", "0.3m", "Radius:=", "0.002m", "Height:=", "0.98m",
                            "WhichAxis:=", "Z", "NumSides:=", "0"], attrs("W1", "\"pec\"", False))
    oEditor.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.002m",
                             "YStart:=", "0m", "ZStart:=", "0m", "Width:=", "0.30m",
                             "Height:=", "0.004m", "WhichAxis:=", "Y"],
                            attrs("FeedSheet", "\"vacuum\"", True))
    oEditor.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.002m",
                             "YStart:=", "0m", "ZStart:=", "1.28m", "Width:=", "0.04m",
                             "Height:=", "0.004m", "WhichAxis:=", "Y"],
                            attrs("CoilSheet", "\"vacuum\"", True))
    oEditor.CreateBox(["NAME:BoxParameters", "XPosition:=", "-25m", "YPosition:=", "-25m",
                       "ZPosition:=", "-2m", "XSize:=", "50m", "YSize:=", "50m",
                       "ZSize:=", "27m"], attrs("AirBox", "\"vacuum\"", True))
mk()
oBound = oDesign.GetModule("BoundarySetup")
oBound.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])
P("faces FeedSheet=%r CoilSheet=%r" % (list(oEditor.GetFaceIDs("FeedSheet")),
                                       list(oEditor.GetFaceIDs("CoilSheet"))))

def run(label, fn):
    try:
        r = fn()
        P("OK   %s -> %r" % (label, r))
        return True
    except Exception, e:
        P("fail %s" % label)
        return False

# ---------------- lumped port variants ----------------
def modes_port(name, sheet, intline_start, intline_end, face_list=None, charimp=None,
               renorm=True, extra=None):
    mode = ["NAME:Mode1", "ModeNum:=", 1, "UseIntLine:=", True,
            "IntLine:=", ["NAME:IntLine", "Start:=", intline_start, "End:=", intline_end],
            "AlignmentGroup:=", 0]
    if charimp:
        mode = mode + ["CharImp:=", charimp]
    p = ["NAME:%s" % name, "Objects:=", [sheet]]
    if face_list is not None:
        p = p + ["Faces:=", face_list]
    p = p + ["NumberOfModes:=", 1, "DoDeembed:=", False,
             "RenormalizeAllTerminals:=", renorm]
    p = p + ["Modes:=", ["NAME:Modes", "Mode:=", mode]]
    if extra:
        p = p + extra
    return oBound.AssignLumpedPort(p)

run("port P1 modes+charimp+faces", lambda: modes_port(
    "LP1", "FeedSheet", ["0m", "0m", "0m"], ["0m", "0m", "0.30m"], face_list=[],
    charimp="Zpi"))
run("port P2 modes no charimp", lambda: modes_port(
    "LP2", "FeedSheet", ["0m", "0m", "0m"], ["0m", "0m", "0.30m"], charimp=None))
run("port P3 modes no charimp no faces", lambda: modes_port(
    "LP3", "FeedSheet", ["0m", "0m", "0m"], ["0m", "0m", "0.30m"]))
run("port P4 modes with renormalize false", lambda: modes_port(
    "LP4", "FeedSheet", ["0m", "0m", "0m"], ["0m", "0m", "0.30m"], charimp="Zpi",
    renorm=False))
run("port P5 terminal list", lambda: oBound.AssignLumpedPort(
    ["NAME:LP5", "Objects:=", ["FeedSheet"], "TerminalIDList:=", [],
     "FullResistance:=", "50ohm", "FullReactance:=", "0ohm"]))
run("port P6 terminal + faces", lambda: oBound.AssignLumpedPort(
    ["NAME:LP6", "Objects:=", ["FeedSheet"], "Faces:=", [], "TerminalIDList:=", [],
     "FullResistance:=", "50ohm", "FullReactance:=", "0ohm"]))
run("port P7 modes full attrs", lambda: modes_port(
    "LP7", "FeedSheet", ["0m", "0m", "0m"], ["0m", "0m", "0.30m"], face_list=[],
    charimp="Zpi", extra=["ShowReporterFilter:=", False, "ReporterFilter:=", [True]]))

# ---------------- AutoIdentifyPorts ----------------
def auto1():
    fid = list(oEditor.GetFaceIDs("FeedSheet"))[0]
    return oBound.AutoIdentifyPorts(["NAME:Faces", fid], False,
                                    ["NAME:ReferenceConductors", "Ground"], "AP1", True)
run("port A1 autoidentify 5arg", auto1)

def auto2():
    fid = list(oEditor.GetFaceIDs("FeedSheet"))[0]
    return oBound.AutoIdentifyPorts(["NAME:Faces", fid],
                                    ["NAME:ReferenceConductors", "Ground"], "AP2", True)
run("port A2 autoidentify 4arg", auto2)

P("excitations now = %r" % (list(oBound.GetExcitations()),))
P("boundaries now = %r" % (list(oBound.GetBoundaries()),))

# ---------------- lumped RLC variants ----------------
def rlc(name, sheet, cl_start, cl_end, key_style, faces=None, rlctype=None):
    p = ["NAME:%s" % name, "Objects:=", [sheet]]
    if faces is not None:
        p = p + ["Faces:=", faces]
    if key_style == "atk":
        p = p + ["NAME:CurrentLine", "Start:=", cl_start, "End:=", cl_end,
                 "UseResist:=", True, "Resistance:=", "1ohm",
                 "UseInduct:=", True, "Inductance:=", "20uH", "UseCap:=", False]
    else:
        p = p + ["CurrentLine:=", ["NAME:CurrentLine", "Start:=", cl_start, "End:=", cl_end],
                 "Resistance:=", "1ohm", "Inductance:=", "20uH", "Capacitance:=", "0"]
    if rlctype:
        p = p + ["RLCType:=", rlctype]
    return oBound.AssignLumpedRLC(p)

run("rlc R1 atk", lambda: rlc("RLC1", "CoilSheet", ["0m", "0m", "1.28m"],
                              ["0m", "0m", "1.32m"], "atk"))
run("rlc R2 nested+faces", lambda: rlc("RLC2", "CoilSheet", ["0m", "0m", "1.28m"],
                                       ["0m", "0m", "1.32m"], "nested", faces=[]))
run("rlc R3 nested+series", lambda: rlc("RLC3", "CoilSheet", ["0m", "0m", "1.28m"],
                                        ["0m", "0m", "1.32m"], "nested", faces=[],
                                        rlctype="Series"))
run("rlc R4 atk+series", lambda: rlc("RLC4", "CoilSheet", ["0m", "0m", "1.28m"],
                                     ["0m", "0m", "1.32m"], "atk", rlctype="Series"))
run("rlc R5 atk+faces", lambda: rlc("RLC5", "CoilSheet", ["0m", "0m", "1.28m"],
                                    ["0m", "0m", "1.32m"], "atk", faces=[]))
run("rlc R6 nested no faces", lambda: rlc("RLC6", "CoilSheet", ["0m", "0m", "1.28m"],
                                          ["0m", "0m", "1.32m"], "nested"))

P("final boundaries=%r exc=%r" % (list(oBound.GetBoundaries()), list(oBound.GetExcitations())))
oProject.Save()
P("PROBE DONE")
