# -*- coding: utf-8 -*-
# whip35.aedt : 8 m base-loaded monopole over 20 m PEC ground.  All coords in METERS.
# Build + verify + solve (single freq 3.55 MHz, 2 adaptive passes).
import sys, os, traceback

ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
PROJ = ANS + r"\whip35.aedt"

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

oDesktop = globals().get("oDesktop")

def attempt(desc, fn):
    try:
        r = fn()
        P("OK   %s" % desc)
        return r
    except Exception, e:
        P("FAIL %s :: %r" % (desc, e))
        return None

def attrs(name, material, si):
    return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
            "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
            "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
            "SolveInside:=", si, "IsMaterialEditable:=", True,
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
            ["NAME:AllTabs", ["NAME:LocalVariableTab", ["NAME:PropServers", "LocalVariables"],
              ["NAME:NewProps", ["NAME:%s" % name, "PropType:=", "VariableProp",
                                 "UserDef:=", True, "Value:=", value]]]])
    attempt("var Lcoil", lambda: add_var("Lcoil", "20uH"))
    attempt("var Rcoil", lambda: add_var("Rcoil", "1ohm"))

    # ground: PEC circle r = 20 m at z=0
    attempt("ground circle", lambda: oEditor.CreateCircle(
        ["NAME:CircleParameters", "IsCovered:=", True, "XCenter:=", "0m", "YCenter:=", "0m",
         "ZCenter:=", "0m", "Radius:=", "20.0m", "WhichAxis:=", "Z", "NumSegments:=", "0"],
        attrs("Ground", "\"pec\"", False)))

    def cyl(name, zc, h):
        return oEditor.CreateCylinder(
            ["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
             "ZCenter:=", "%sm" % zc, "Radius:=", "0.002m", "Height:=", "%sm" % h,
             "WhichAxis:=", "Z", "NumSides:=", "0"],
            attrs(name, "\"pec\"", False))
    attempt("cyl lower 0.30-1.28", lambda: cyl("WhipLower", 0.30, 0.98))
    attempt("cyl upper 1.32-8.30", lambda: cyl("WhipUpper", 1.32, 6.98))

    # feed sheet: plane y=0, x=-2..2 mm, z=0..0.30 m   (WhichAxis Y: Width->Z, Height->X)
    attempt("feed sheet", lambda: oEditor.CreateRectangle(
        ["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.002m",
         "YStart:=", "0m", "ZStart:=", "0m", "Width:=", "0.30m", "Height:=", "0.004m",
         "WhichAxis:=", "Y"], attrs("FeedSheet", "\"vacuum\"", True)))
    # coil sheet: plane y=0, x=-2..2 mm, z=1.28..1.32 m
    attempt("coil sheet", lambda: oEditor.CreateRectangle(
        ["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.002m",
         "YStart:=", "0m", "ZStart:=", "1.28m", "Width:=", "0.04m", "Height:=", "0.004m",
         "WhichAxis:=", "Y"], attrs("CoilSheet", "\"vacuum\"", True)))

    # model bbox before air box -> verify whip extents
    attempt("bbox", lambda: P("model bbox before air = %r" % (list(oEditor.GetModelBoundingBox()),)))

    attempt("air box", lambda: oEditor.CreateBox(
        ["NAME:BoxParameters", "XPosition:=", "-25m", "YPosition:=", "-25m",
         "ZPosition:=", "-2m", "XSize:=", "50m", "YSize:=", "50m", "ZSize:=", "27m"],
        attrs("AirBox", "\"vacuum\"", True)))

    oBound = oDesign.GetModule("BoundarySetup")
    attempt("AssignRadiation", lambda: oBound.AssignRadiation(
        ["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []]))

    PORT = ["NAME:LumpedPort1", "Objects:=", ["FeedSheet"], "NumberOfModes:=", 1,
            "DoDeembed:=", False, "RenormalizeAllTerminals:=", True,
            "Modes:=", ["NAME:Modes",
                        "Mode:=", ["NAME:Mode1", "ModeNum:=", 1, "UseIntLine:=", True,
                                   "IntLine:=", ["NAME:IntLine",
                                                 "Start:=", ["0m", "0m", "0m"],
                                                 "End:=", ["0m", "0m", "0.30m"]],
                                   "AlignmentGroup:=", 0, "CharImp:=", "Zpi"]]]
    attempt("AssignLumpedPort", lambda: oBound.AssignLumpedPort(list(PORT)))

    attempt("AssignLumpedRLC", lambda: oBound.AssignLumpedRLC(
        ["NAME:LumpedRLC1", "Objects:=", ["CoilSheet"],
         "NAME:CurrentLine", "Start:=", ["0m", "0m", "1.28m"],
         "End:=", ["0m", "0m", "1.32m"],
         "UseResist:=", True, "Resistance:=", "Rcoil",
         "UseInduct:=", True, "Inductance:=", "Lcoil",
         "UseCap:=", False]))

    attempt("bounds", lambda: P("boundaries=%r" % (list(oBound.GetBoundaries()),)))
    attempt("excs", lambda: P("excitations=%r" % (list(oBound.GetExcitations()),)))

    attempt("mesh op", lambda: oDesign.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:len1", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["WhipLower", "WhipUpper", "CoilSheet", "FeedSheet"],
         "RestrictElem:=", False, "NumMaxElem:=", 100000,
         "RestrictLength:=", True, "MaxLength:=", "1m"]))

    SETUP = ["NAME:Setup1", "SolveType:=", "Single", "Frequency:=", "3.55MHz",
             "MaxDeltaS:=", 0.02, "MaximumPasses:=", 2, "MinimumPasses:=", 1,
             "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 30,
             "IsEnabled:=", True, "BasisOrder:=", 1, "DoLambdaRefine:=", True,
             "DoMaterialLambda:=", True]
    attempt("InsertSetup", lambda: oDesign.GetModule("AnalysisSetup").InsertSetup(
        "HfssDriven", list(SETUP)))

    oProject.Save()
    P("saved")
    if oBound.GetExcitations() and len(oBound.GetBoundaries()) >= 2:
        P("starting Analyze...")
        try:
            oDesign.Analyze("Setup1")
            P("Analyze returned OK")
            oProject.Save()
        except Exception, e:
            P("Analyze FAIL %r" % (e,))
    else:
        P("SKIP solve - boundaries incomplete")
    P("WHIP BUILD3 DONE")

try:
    main()
except Exception, e:
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
