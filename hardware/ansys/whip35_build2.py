# -*- coding: utf-8 -*-
# Build whip35.aedt (no solve) - verify geometry & boundaries.  IronPython 2.7
import sys, os, traceback

ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
PROJ = os.path.join(ANS, "whip35.aedt")

def P(msg):
    print("## %s" % msg)
    try:
        sys.stdout.flush()
    except:
        pass

oDesktop = globals().get("oDesktop")
P("desktop ver=%s" % oDesktop.GetVersion())

def attempt(desc, fn):
    try:
        r = fn()
        P("OK   %s" % desc)
        return r
    except Exception, e:
        P("FAIL %s :: %r" % (desc, e))
        return None

def try_variants(desc, variants):
    for label, fn in variants:
        try:
            r = fn()
            P("OK   %s [%s]" % (desc, label))
            return label, r
        except Exception, e:
            P("fail %s [%s] :: %r" % (desc, label, e))
    return None, None

def attrs(name, material, solve_inside):
    return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
            "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
            "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
            "SolveInside:=", solve_inside, "IsMaterialEditable:=", True,
            "UseMaterialAppearance:=", False, "IsLightweight:=", False]

def main():
    oDesktop.ClearMessages("", "", 2)
    oProject = oDesktop.NewProject()
    attempt("SaveAs", lambda: oProject.SaveAs(PROJ, True))
    attempt("InsertDesign", lambda: oProject.InsertDesign("HFSS", "whip35", "DrivenModal", ""))
    oDesign = oProject.SetActiveDesign("whip35")
    oEditor = oDesign.SetActiveEditor("3D Modeler")

    def add_var(name, value):
        return oDesign.ChangeProperty(
            ["NAME:AllTabs",
             ["NAME:LocalVariableTab",
              ["NAME:PropServers", "LocalVariables"],
              ["NAME:NewProps",
               ["NAME:%s" % name, "PropType:=", "VariableProp", "UserDef:=", True,
                "Value:=", value]]]])
    attempt("var Lcoil", lambda: add_var("Lcoil", "20uH"))
    attempt("var Rcoil", lambda: add_var("Rcoil", "1ohm"))

    # ground plane PEC circle r=20 m
    attempt("ground circle", lambda: oEditor.CreateCircle(
        ["NAME:CircleParameters", "IsCovered:=", True, "XCenter:=", "0mm", "YCenter:=", "0mm",
         "ZCenter:=", "0mm", "Radius:=", "20m", "WhichAxis:=", "Z", "NumSegments:=", "0"],
        attrs("Ground", "\"pec\"", False)))

    def cyl(name, zc, h):
        return oEditor.CreateCylinder(
            ["NAME:CylinderParameters", "XCenter:=", "0mm", "YCenter:=", "0mm",
             "ZCenter:=", "%sm" % zc, "Radius:=", "2mm", "Height:=", "%sm" % h,
             "WhichAxis:=", "Z", "NumSides:=", "0"],
            attrs(name, "\"pec\"", False))
    attempt("cyl lower", lambda: cyl("WhipLower", 0.79, 0.98))
    attempt("cyl upper", lambda: cyl("WhipUpper", 4.81, 6.98))

    def rect(name, x0, z0, width, height):
        return oEditor.CreateRectangle(
            ["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "%smm" % x0,
             "YStart:=", "0mm", "ZStart:=", "%sm" % z0, "Width:=", "%smm" % width,
             "Height:=", "%sm" % height, "WhichAxis:=", "Y"],
            attrs(name, "\"vacuum\"", True))
    attempt("feed sheet", lambda: rect("FeedSheet", -2.0, 0.0, 4.0, 0.30))
    attempt("coil sheet", lambda: rect("CoilSheet", -2.0, 1.28, 4.0, 0.04))

    attempt("air box", lambda: oEditor.CreateBox(
        ["NAME:BoxParameters", "XPosition:=", "-25m", "YPosition:=", "-25m",
         "ZPosition:=", "-2m", "XSize:=", "50m", "YSize:=", "50m", "ZSize:=", "27m"],
        attrs("AirBox", "\"vacuum\"", True)))

    # ---- geometry verification
    def to_m(s):
        s = str(s).strip()
        for suf, mul in (("mm", 1e-3), ("um", 1e-6), ("cm", 1e-2), ("in", 0.0254),
                         ("mil", 25.4e-6), ("m", 1.0)):
            if s.endswith(suf):
                return float(s[:-len(suf)]) * mul
        return float(s)

    def dump_geom():
        for nm in ["WhipLower", "WhipUpper", "FeedSheet", "CoilSheet", "AirBox", "Ground"]:
            try:
                vids = oEditor.GetVertexIDsFromObject(nm)
                pts = [[to_m(c) for c in oEditor.GetVertexPosition(v)] for v in vids]
                if not pts:
                    P("geom %s: NO VERTICES" % nm); continue
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
                P("geom %s: nv=%d x=[%.4g,%.4g] y=[%.4g,%.4g] z=[%.4g,%.4g]" %
                  (nm, len(pts), min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
            except Exception, e:
                P("geom %s FAIL %r" % (nm, e))
    dump_geom()

    oBound = oDesign.GetModule("BoundarySetup")

    # ---- radiation boundary
    def rad_v1():
        return oBound.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])
    def rad_v2():
        f = list(oEditor.GetFaceIDs("AirBox"))
        P("AirBox face ids=%r" % (f,))
        return oBound.AssignRadiation(["NAME:Rad1", "Faces:=", f, "Objects:=", []])
    def rad_v3():
        f = list(oEditor.GetFaceIDs("AirBox"))
        return oBound.AssignRadiation(["NAME:Rad1", "Objects:=", [], "Faces:=", f])
    try_variants("AssignRadiation", [("obj", rad_v1), ("facesFO", rad_v2), ("facesOF", rad_v3)])

    # ---- lumped port (standard Modes/IntLine format)
    PORT = ["NAME:LumpedPort1", "Objects:=", ["FeedSheet"], "Faces:=", [],
            "NumberOfModes:=", 1, "DoDeembed:=", False, "RenormalizeAllTerminals:=", True,
            "Modes:=", ["NAME:Modes",
                        "Mode:=", ["NAME:Mode1", "ModeNum:=", 1, "UseIntLine:=", True,
                                   "IntLine:=", ["NAME:IntLine",
                                                 "Start:=", ["0mm", "0mm", "0mm"],
                                                 "End:=", ["0mm", "0mm", "0.30m"]],
                                   "AlignmentGroup:=", 0, "CharImp:=", "Zpi"]],
            "ShowReporterFilter:=", False, "ReporterFilter:=", [True]]
    PORT2 = ["NAME:LumpedPort1", "Objects:=", ["FeedSheet"], "TerminalIDList:=", [],
             "FullResistance:=", "50ohm", "FullReactance:=", "0ohm"]
    try_variants("AssignLumpedPort", [
        ("modes", lambda: oBound.AssignLumpedPort(list(PORT))),
        ("terminal", lambda: oBound.AssignLumpedPort(list(PORT2)))])

    # ---- lumped RLC (official ATK format: UseResist/UseInduct/UseCap)
    def rlc():
        return oBound.AssignLumpedRLC(
            ["NAME:LumpedRLC1", "Objects:=", ["CoilSheet"],
             "NAME:CurrentLine", "Start:=", ["0mm", "0mm", "1.28m"],
             "End:=", ["0mm", "0mm", "1.32m"],
             "UseResist:=", True, "Resistance:=", "Rcoil",
             "UseInduct:=", True, "Inductance:=", "Lcoil",
             "UseCap:=", False])
    def rlc2():
        return oBound.AssignLumpedRLC(
            ["NAME:LumpedRLC1", "Objects:=", ["CoilSheet"],
             "CurrentLine:=", ["NAME:CurrentLine", "Start:=", ["0mm", "0mm", "1.28m"],
                               "End:=", ["0mm", "0mm", "1.32m"]],
             "Resistance:=", "Rcoil", "Inductance:=", "Lcoil", "Capacitance:=", "0",
             "RLCType:=", "Series"])
    try_variants("AssignLumpedRLC", [("atk", rlc), ("rlcType", rlc2)])

    # ---- dump boundary state
    attempt("GetBoundaries", lambda: P("boundaries=%r" % (list(oBound.GetBoundaries()),)))
    attempt("GetExcitations", lambda: P("excitations=%r" % (list(oBound.GetExcitations()),)))

    # ---- mesh op
    def mesh_op():
        oMesh = oDesign.GetModule("MeshSetup")
        return oMesh.AssignLengthOp(["NAME:len1", "RefineInside:=", False, "Enabled:=", True,
                                     "Objects:=", ["WhipLower", "WhipUpper", "CoilSheet", "FeedSheet"],
                                     "RestrictElem:=", False, "NumMaxElem:=", 100000,
                                     "RestrictLength:=", True, "MaxLength:=", "1m"])
    attempt("mesh length op", mesh_op)

    # ---- setup
    SETUP = ["NAME:Setup1", "SolveType:=", "Single", "Frequency:=", "3.55MHz",
             "MaxDeltaS:=", 0.02, "MaximumPasses:=", 2, "MinimumPasses:=", 1,
             "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 30,
             "IsEnabled:=", True, "BasisOrder:=", 1, "DoLambdaRefine:=", True,
             "DoMaterialLambda:=", True]
    attempt("InsertSetup", lambda: oDesign.GetModule("AnalysisSetup").InsertSetup("HfssDriven", list(SETUP)))
    attempt("dump setups", lambda: P("setups=%r" % (list(oDesign.GetModule("AnalysisSetup").GetSetups()),)))

    oProject.Save()
    P("saved %s" % PROJ)
    P("BUILD DONE")

main()
