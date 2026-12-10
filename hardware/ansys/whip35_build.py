# -*- coding: utf-8 -*-
# Build & solve whip35.aedt : 8 m base-loaded monopole over 20 m PEC ground.
# IronPython 2.7 (AEDT batch).  All output -> whip35_build.log via append writes.
import sys, os, traceback

ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
LOG = os.path.join(ANS, "whip35_build.log")
PROJ = os.path.join(ANS, "whip35.aedt")

def log(msg):
    f = open(LOG, "a")
    f.write(str(msg) + "\n")
    f.flush()
    f.close()

def reset_log():
    f = open(LOG, "w"); f.write("=== whip35 build ===\n"); f.close()

def attempt(desc, fn):
    """Run fn(), return (ok, result); log exceptions."""
    try:
        r = fn()
        log("OK   %s" % desc)
        return True, r
    except Exception, e:
        log("FAIL %s :: %r" % (desc, e))
        return False, None

def try_variants(desc, variants):
    """variants: list of (label, callable). Returns (ok, label, result)."""
    for label, fn in variants:
        try:
            r = fn()
            log("OK   %s [%s]" % (desc, label))
            return True, label, r
        except Exception, e:
            log("fail %s [%s] :: %r" % (desc, label, e))
    return False, None, None


def main():
    reset_log()
    log("python=%s" % sys.version)
    oDesktop = globals().get("oDesktop")
    log("desktop=%s ver=%s" % (oDesktop, oDesktop.GetVersion()))

    oDesktop.ClearMessages("", "", 2)
    # ---- start from a clean project (do not touch the user's desktop projects)
    oProject = oDesktop.NewProject()
    attempt("SaveAs", lambda: oProject.SaveAs(PROJ, True))

    attempt("InsertDesign", lambda: oProject.InsertDesign("HFSS", "whip35", "DrivenModal", ""))
    oDesign = oProject.SetActiveDesign("whip35")
    oEditor = oDesign.SetActiveEditor("3D Modeler")

    # ---------------- design variables ----------------
    def add_var(name, value):
        return oDesign.ChangeProperty(
            ["NAME:AllTabs",
             ["NAME:LocalVariableTab",
              ["NAME:PropServers", "LocalVariables"],
              ["NAME:NewProps",
               ["NAME:%s" % name, "PropType:=", "VariableProp", "UserDef:=", True, "Value:=", value]]]])

    attempt("var Lcoil", lambda: add_var("Lcoil", "20uH"))
    attempt("var Rcoil", lambda: add_var("Rcoil", "1ohm"))

    ATT = ["NAME:Attributes", "Flags:=", "", "Color:=", "(143 175 143)", "Transparency:=", 0,
           "PartCoordinateSystem:=", "Global", "UDMId:=", "", "SurfaceMaterialValue:=", "\"\"",
           "SolveInside:=", False, "IsMaterialEditable:=", True, "UseMaterialAppearance:=", False,
           "IsLightweight:=", False]

    def attrs(name, material="\"pec\"", solve_inside=False):
        a = list(ATT)
        a.insert(1, "Name:=")
        a.insert(2, name)
        a.extend(["MaterialValue:=", material])
        # rebuild properly: NAME:Attributes, Name, Flags, ...
        return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
                "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
                "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
                "SolveInside:=", solve_inside, "IsMaterialEditable:=", True,
                "UseMaterialAppearance:=", False, "IsLightweight:=", False]

    # ---------------- ground plane : PEC circle r=20 m at z=0 ----------------
    def make_ground():
        return oEditor.CreateCircle(
            ["NAME:CircleParameters", "IsCovered:=", True, "XCenter:=", "0mm", "YCenter:=",
             "0mm", "ZCenter:=", "0mm", "Radius:=", "20m", "WhichAxis:=", "Z", "NumSegments:=", "0"],
            attrs("Ground", "\"pec\"", False))
    attempt("ground circle", make_ground)

    # ---------------- whip conductor: lower 0.30..1.28, upper 1.32..8.30 ----------------
    def cyl(name, zc, h):
        return oEditor.CreateCylinder(
            ["NAME:CylinderParameters", "XCenter:=", "0mm", "YCenter:=", "0mm",
             "ZCenter:=", "%sm" % zc, "Radius:=", "2mm", "Height:=", "%sm" % h,
             "WhichAxis:=", "Z", "NumSides:=", "0"],
            attrs(name, "\"pec\"", False))
    attempt("cyl lower", lambda: cyl("WhipLower", 0.79, 0.98))    # 0.30 .. 1.28
    attempt("cyl upper", lambda: cyl("WhipUpper", 4.81, 6.98))    # 1.32 .. 8.30

    # ---------------- feed sheet: x=-2..2mm, y=0, z=0..0.30 ----------------
    def rect(name, x0, z0, width, height, axis="Y"):
        return oEditor.CreateRectangle(
            ["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "%smm" % x0,
             "YStart:=", "0mm", "ZStart:=", "%sm" % z0, "Width:=", "%smm" % width,
             "Height:=", "%sm" % height, "WhichAxis:=", axis],
            attrs(name, "\"vacuum\"", False))
    # rectangle in plane normal to Y at y=0 ; XStart=-2mm width 4mm, ZStart=0 height 0.30m
    attempt("feed sheet", lambda: rect("FeedSheet", -2.0, 0.0, 4.0, 0.30, "Y"))
    # ---------------- coil sheet: z=1.28..1.32 ----------------
    attempt("coil sheet", lambda: rect("CoilSheet", -2.0, 1.28, 4.0, 0.04, "Y"))

    # ---------------- air box & radiation ----------------
    def make_box():
        return oEditor.CreateBox(
            ["NAME:BoxParameters", "XPosition:=", "-25m", "YPosition:=", "-25m",
             "ZPosition:=", "-2m", "XSize:=", "50m", "YSize:=", "50m", "ZSize:=", "27m"],
            attrs("AirBox", "\"vacuum\"", True))
    attempt("air box", make_box)

    oBound = oDesign.GetModule("BoundarySetup")

    def rad_faces():
        faces = oEditor.GetFaceIDs("AirBox")
        log("AirBox faces=%s" % str(faces))
        return oBound.AssignRadiation(
            ["NAME:Rad1", "Mode:=", "All", "Faces:=", list(faces), "Objects:=", []])
    ok, _, _ = try_variants("AssignRadiation", [
        ("faces+mode", rad_faces),
        ("obj", lambda: oBound.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])),
    ])

    # ---------------- lumped port ----------------
    PORT_PROPS = ["NAME:LumpedPort1", "Objects:=", ["FeedSheet"], "NumberOfModes:=", 1,
                  "DoDeembed:=", False, "RenormalizeAllTerminals:=", True,
                  "Modes:=", ["NAME:Modes",
                              "Mode:=", ["NAME:Mode1", "ModeNum:=", 1, "UseIntLine:=", True,
                                         "IntLine:=", ["NAME:IntLine",
                                                       "Start:=", ["0mm", "0mm", "0mm"],
                                                       "End:=", ["0mm", "0mm", "0.30m"]],
                                         "AlignmentGroup:=", 0, "CharImp:=", "Zpi"]],
                  "ShowReporterFilter:=", False, "ReporterFilter:=", [True]]
    ok, _, _ = try_variants("AssignLumpedPort", [
        ("std", lambda: oBound.AssignLumpedPort(PORT_PROPS)),
        ("noRenorm", lambda: oBound.AssignLumpedPort(
            ["NAME:LumpedPort1", "Objects:=", ["FeedSheet"], "NumberOfModes:=", 1,
             "DoDeembed:=", False,
             "Modes:=", ["NAME:Modes", "Mode:=", ["NAME:Mode1", "ModeNum:=", 1,
                         "UseIntLine:=", True,
                         "IntLine:=", ["NAME:IntLine",
                                       "Start:=", ["0mm", "0mm", "0mm"],
                                       "End:=", ["0mm", "0mm", "0.30m"]],
                         "AlignmentGroup:=", 0, "CharImp:=", "Zpi"]]])),
    ])

    # ---------------- lumped RLC (loading coil) ----------------
    RLC_BASE = ["NAME:LumpedRLC1", "Objects:=", ["CoilSheet"],
                "CurrentLine:=", ["NAME:CurrentLine",
                                  "Start:=", ["0mm", "0mm", "1.28m"],
                                  "End:=", ["0mm", "0mm", "1.32m"]],
                "Resistance:=", "Rcoil", "Inductance:=", "Lcoil", "Capacitance:=", "0",
                "DoDeembed:=", False]
    def rlc_extra(extra):
        p = list(RLC_BASE)
        for i in range(0, len(extra), 2):
            p.append(extra[i]); p.append(extra[i + 1])
        return oBound.AssignLumpedRLC(p)
    ok, label, _ = try_variants("AssignLumpedRLC", [
        ("series", lambda: rlc_extra(["RLCType:=", "Series"])),
        ("type", lambda: rlc_extra(["Type:=", "Series"])),
        ("plain", lambda: oBound.AssignLumpedRLC(list(RLC_BASE))),
    ])
    log("RLC variant=%s" % str(label))

    # ---------------- reports: dump boundaries so we can see names ----------------
    attempt("dump boundaries", lambda: log("boundaries=%s excitations=%s" % (
        str(oBound.GetBoundaries()), str(oDesign.GetModule("BoundarySetup").GetExcitations()))))

    # ---------------- setup ----------------
    oSetup = oDesign.GetModule("AnalysisSetup")
    SETUP = ["NAME:Setup1", "SolveType:=", "Single", "Frequency:=", "3.55MHz",
             "MaxDeltaS:=", 0.02, "MaximumPasses:=", 2, "MinimumPasses:=", 1,
             "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 30,
             "IsEnabled:=", True, "BasisOrder:=", 1, "DoLambdaRefine:=", True,
             "DoMaterialLambda:=", True]
    attempt("InsertSetup", lambda: oSetup.InsertSetup("HfssDriven", SETUP))

    # mesh op: coarse max length 1 m on the conductors
    def mesh_op():
        oMesh = oDesign.GetModule("MeshSetup")
        oMesh.AssignLengthOp(["NAME:len1", "RefineInside:=", False, "Enabled:=", True,
                              "Objects:=", ["WhipLower", "WhipUpper", "CoilSheet", "FeedSheet"],
                              "RestrictElem:=", False, "NumMaxElem:=", 100000,
                              "RestrictLength:=", True, "MaxLength:=", "1m"])
    attempt("mesh length op", mesh_op)

    # ---------------- geometry verification: dump vertex extents ----------------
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
                pts = []
                for v in vids:
                    pts.append([to_m(c) for c in oEditor.GetVertexPosition(v)])
                if not pts:
                    log("geom %s: no vertices (circle?)" % nm)
                    continue
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
                log("geom %s: nv=%d x=[%.4g,%.4g] y=[%.4g,%.4g] z=[%.4g,%.4g]" %
                    (nm, len(pts), min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
            except Exception, e:
                log("geom %s FAIL %r" % (nm, e))
    dump_geom()

    oProject.Save()
    log("saved project")
    log("=== build done, starting solve ===")

    oDesign.Analyze("Setup1")
    log("=== analyze done ===")
    oProject.Save()

    # quick S-parameter report attempt
    oReport = oDesign.GetModule("ReportSetup")
    def mkrep(name, expr_list):
        return oReport.CreateReport(name, "Modal Solution Data", "Rectangular Plot",
                                    "Setup1 : LastAdaptive", ["Domain:=", "Sweep"],
                                    ["Freq:=", ["All"]],
                                    ["X Component:=", "Freq",
                                     "Y Component:=", expr_list], [])
    for cand in [["re(S(Port1,Port1))", "im(S(Port1,Port1))"],
                 ["re(S(LumpedPort1,LumpedPort1))", "im(S(LumpedPort1,LumpedPort1))"],
                 ["re(Zt(Port1,Port1))", "im(Zt(Port1,Port1))"]]:
        try:
            mkrep("R_%s" % cand[0].split("(")[0], cand)
            log("report OK with %s" % str(cand))
            break
        except Exception, e:
            log("report fail %s :: %r" % (str(cand), e))

    log("=== whip35 ALL DONE ===")

try:
    main()
except Exception, e:
    log("MAIN FAIL %r" % (e,))
    log(traceback.format_exc())
