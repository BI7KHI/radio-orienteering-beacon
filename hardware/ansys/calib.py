# -*- coding: utf-8 -*-
# Calibrate CreateRectangle WhichAxis conventions and units; also test port/RLC variants.
import sys, traceback
ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
PROJ = ANS + r"\calib.aedt"

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

oDesktop = globals().get("oDesktop")
oDesktop.ClearMessages("", "", 2)
oProject = oDesktop.NewProject()
oProject.SaveAs(PROJ, True)
oProject.InsertDesign("HFSS", "cal", "DrivenModal", "")
oDesign = oProject.SetActiveDesign("cal")
oEditor = oDesign.SetActiveEditor("3D Modeler")

def attrs(name, material, si):
    return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
            "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
            "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
            "SolveInside:=", si, "IsMaterialEditable:=", True,
            "UseMaterialAppearance:=", False, "IsLightweight:=", False]

# reference box 1 m cube to calibrate units
oEditor.CreateBox(["NAME:BoxParameters", "XPosition:=", "0m", "YPosition:=", "0m",
                   "ZPosition:=", "0m", "XSize:=", "1m", "YSize:=", "2m", "ZSize:=", "3m"],
                  attrs("RefBox", "\"vacuum\"", True))

def mkrect(name, axis, xs, ys, zs, w, h):
    return oEditor.CreateRectangle(
        ["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", xs, "YStart:=", ys,
         "ZStart:=", zs, "Width:=", w, "Height:=", h, "WhichAxis:=", axis],
        attrs(name, "\"vacuum\"", True))

for axis in ["Z", "Y", "X"]:
    try:
        mkrect("R_%s" % axis, axis, "-2mm", "0mm", "0.5m", "4mm", "0.30m")
    except Exception, e:
        P("rect %s fail %r" % (axis, e))

def rawpos():
    for nm in ["RefBox", "R_Z", "R_Y", "R_X"]:
        try:
            vids = oEditor.GetVertexIDsFromObject(nm)
            out = []
            for v in vids:
                out.append([str(c) for c in oEditor.GetVertexPosition(v)])
            P("%s nv=%d %r" % (nm, len(out), out))
        except Exception, e:
            P("%s FAIL %r" % (nm, e))
rawpos()

P("--- messages after geom ---")
try:
    for sev, nm in [(0, "info"), (1, "warn"), (2, "error")]:
        try:
            m = oDesktop.GetMessages("", "", sev)
            if m and len(m) > 0:
                P("msg[%s]=%r" % (nm, list(m)[-6:]))
        except Exception, e:
            P("GetMessages(%d) fail %r" % (sev, e))
except Exception, e:
    P("msgs fail %r" % e)

# --- port tests on a big vertical sheet
def attrs2(name):
    return attrs(name, "\"vacuum\"", True)
oEditor.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.002m",
                         "YStart:=", "0m", "ZStart:=", "0m", "Width:=", "0.300m",
                         "Height:=", "0.004m", "WhichAxis:=", "X"], attrs("PortSheet", "\"vacuum\"", True))
vids = oEditor.GetVertexIDsFromObject("PortSheet")
P("PortSheet verts=%r" % ([oEditor.GetVertexPosition(v) for v in vids],))

oBound = oDesign.GetModule("BoundarySetup")
cands = [
 ("A", ["NAME:LumpedPort1", "Objects:=", ["PortSheet"], "NumberOfModes:=", 1,
        "DoDeembed:=", False, "RenormalizeAllTerminals:=", True,
        "Modes:=", ["NAME:Modes", "Mode:=", ["NAME:Mode1", "ModeNum:=", 1, "UseIntLine:=", True,
                    "IntLine:=", ["NAME:IntLine", "Start:=", ["0m", "0m", "0m"],
                                  "End:=", ["0m", "0m", "0.3m"]],
                    "AlignmentGroup:=", 0, "CharImp:=", "Zpi"]]]),
 ("B", ["NAME:LumpedPort2", "Objects:=", ["PortSheet"], "Faces:=", [], "NumberOfModes:=", 1,
        "DoDeembed:=", False, "RenormalizeAllTerminals:=", True,
        "Modes:=", ["NAME:Modes", "Mode:=", ["NAME:Mode1", "ModeNum:=", 1, "UseIntLine:=", True,
                    "IntLine:=", ["NAME:IntLine", "Start:=", ["0m", "0m", "0m"],
                                  "End:=", ["0m", "0m", "0.3m"]],
                    "AlignmentGroup:=", 0, "CharImp:=", "Zpi"]],
        "ShowReporterFilter:=", False, "ReporterFilter:=", [True]]),
 ("C", ["NAME:LumpedPort3", "Objects:=", ["PortSheet"], "TerminalIDList:=", [],
        "FullResistance:=", "50ohm", "FullReactance:=", "0ohm"]),
]
for lbl, p in cands:
    try:
        oBound.AssignLumpedPort(p)
        P("port %s OK" % lbl)
    except Exception, e:
        P("port %s FAIL %r" % (lbl, e))
        try:
            m = oDesktop.GetMessages("cal", "cal", 2)
            P("  lastErr=%r" % (list(m)[-2:],))
        except Exception, e2:
            P("  msgfail %r" % (e2,))

P("bounds=%r exc=%r" % (list(oBound.GetBoundaries()), list(oBound.GetExcitations())))
oProject.Save()
P("CALIB DONE")
