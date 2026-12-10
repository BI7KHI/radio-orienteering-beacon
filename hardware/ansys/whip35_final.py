# -*- coding: utf-8 -*-
# whip35.aedt  : 8 m base-loaded telescopic whip over 20 m PEC ground plane.
# Coil at z=1.28..1.32 m modelled as an equivalent series impedance sheet
#   (lumped-RLC boundary API unavailable -> impedance boundary, per-square value
#    = (Rcoil + j*2*pi*3.55e6*Lcoil) / (0.04 m / 0.004 m) = Z/10 ).
# Feed: lumped port on the 0.30 m feed sheet (AutoIdentifyPorts vs Ground).
import sys, os, traceback

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    PROJ = ANS + r"\whip35.aedt"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)
    proj = oDesktop.NewProject()
    proj.SaveAs(PROJ, True)
    proj.InsertDesign("HFSS", "whip35", "DrivenModal", "")
    des = proj.SetActiveDesign("whip35")
    ed = des.SetActiveEditor("3D Modeler")

    def attrs(name, material, si):
        return ["NAME:Attributes", "Name:=", name, "Flags:=", "", "Color:=", "(143 175 143)",
                "Transparency:=", 0, "PartCoordinateSystem:=", "Global", "UDMId:=", "",
                "MaterialValue:=", material, "SurfaceMaterialValue:=", "\"\"",
                "SolveInside:=", si, "IsMaterialEditable:=", True,
                "UseMaterialAppearance:=", False, "IsLightweight:=", False]

    def setvar(name, value):
        return des.ChangeProperty(
            ["NAME:AllTabs", ["NAME:LocalVariableTab", ["NAME:PropServers", "LocalVariables"],
              ["NAME:NewProps", ["NAME:%s" % name, "PropType:=", "VariableProp",
                                 "UserDef:=", True, "Value:=", value]]]])

    setvar("Lcoil", "20uH")
    setvar("Rcoil", "1ohm")
    # series impedance of the coil, expressed as ohm/square on a 40mm x 4mm sheet
    setvar("Xcoil", "2*pi*3.55e6*Lcoil/10")
    setvar("Rsh", "Rcoil/10")

    # --- ground plane: PEC disc r=20 m at z=0
    ed.CreateCircle(["NAME:CircleParameters", "IsCovered:=", True, "XCenter:=", "0m",
                     "YCenter:=", "0m", "ZCenter:=", "0m", "Radius:=", "20.0m",
                     "WhichAxis:=", "Z", "NumSegments:=", "0"],
                    attrs("Ground", "\"pec\"", False))
    # --- whip: lower 0.30..1.28 m, upper 1.32..8.30 m  (radius 2 mm)
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                       "ZCenter:=", "0.30m", "Radius:=", "0.002m", "Height:=", "0.98m",
                       "WhichAxis:=", "Z", "NumSides:=", "0"],
                      attrs("WhipLower", "\"pec\"", False))
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                       "ZCenter:=", "1.32m", "Radius:=", "0.002m", "Height:=", "6.98m",
                       "WhichAxis:=", "Z", "NumSides:=", "0"],
                      attrs("WhipUpper", "\"pec\"", False))
    # --- feed sheet x=-2..2mm, y=0, z=0..0.30 m
    ed.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.002m",
                        "YStart:=", "0m", "ZStart:=", "0m", "Width:=", "0.30m",
                        "Height:=", "0.004m", "WhichAxis:=", "Y"],
                       attrs("FeedSheet", "\"vacuum\"", True))
    # --- coil sheet x=-2..2mm, y=0, z=1.28..1.32 m
    ed.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True, "XStart:=", "-0.002m",
                        "YStart:=", "0m", "ZStart:=", "1.28m", "Width:=", "0.04m",
                        "Height:=", "0.004m", "WhichAxis:=", "Y"],
                       attrs("CoilSheet", "\"vacuum\"", True))
    P("model bbox = %r" % (list(ed.GetModelBoundingBox()),))

    # --- air box + radiation
    ed.CreateBox(["NAME:BoxParameters", "XPosition:=", "-25m", "YPosition:=", "-25m",
                  "ZPosition:=", "-2m", "XSize:=", "50m", "YSize:=", "50m",
                  "ZSize:=", "27m"], attrs("AirBox", "\"vacuum\"", True))
    bnd = des.GetModule("BoundarySetup")
    bnd.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])

    # --- loading coil as equivalent series impedance sheet
    bnd.AssignImpedance(["NAME:CoilRLC", "Objects:=", ["CoilSheet"], "Faces:=", [],
                         "IsInternal:=", True,
                         "Resistance:=", "Rsh", "Reactance:=", "Xcoil"])
    # --- lumped port on the feed sheet, reference = Ground
    fid = list(ed.GetFaceIDs("FeedSheet"))[0]
    bnd.AutoIdentifyPorts(["NAME:Faces", fid], False,
                          ["NAME:ReferenceConductors", "Ground"], "Port1", True)
    P("excitations=%r" % (list(bnd.GetExcitations()),))
    P("boundaries=%r" % (list(bnd.GetBoundaries()),))

    # --- coarse mesh on conductors (1 m max length)
    des.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:len1", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["WhipLower", "WhipUpper", "CoilSheet", "FeedSheet"],
         "RestrictElem:=", False, "NumMaxElem:=", 100000,
         "RestrictLength:=", True, "MaxLength:=", "1m"])

    # --- analysis setup: driven modal, 3.55 MHz, 2 adaptive passes
    des.GetModule("AnalysisSetup").InsertSetup(
        "HfssDriven",
        ["NAME:Setup1", "SolveType:=", "Single", "Frequency:=", "3.55MHz",
         "MaxDeltaS:=", 0.02, "MaximumPasses:=", 2, "MinimumPasses:=", 1,
         "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 30,
         "IsEnabled:=", True, "BasisOrder:=", 1, "DoLambdaRefine:=", True,
         "DoMaterialLambda:=", True])

    # --- discrete frequency sweep 3.51 ... 3.60 MHz (10 kHz step)
    des.GetModule("AnalysisSetup").InsertFrequencySweep(
        "Setup1", ["NAME:Sweep1", "IsEnabled:=", True, "RangeType:=", "LinearCount",
                   "RangeStart:=", "3.51MHz", "RangeEnd:=", "3.60MHz", "RangeCount:=", 10,
                   "Type:=", "Discrete", "SaveFields:=", False, "SaveRadFields:=", False,
                   "GenerateSurfaceCurrent:=", False])
    P("sweeps=%r" % (list(des.GetModule("AnalysisSetup").GetSweeps("Setup1")),))

    proj.Save()
    P("--- analyzing ---")
    des.Analyze("Setup1")
    P("analyze OK")
    proj.Save()

    # --- export S11 (real/imag) from the sweep
    rep = des.GetModule("ReportSetup")
    def mk(exprs, sol="Setup1 : Sweep1"):
        return rep.CreateReport("S11", "Modal Solution Data", "Rectangular Plot", sol,
                                ["Domain:=", "Sweep"], ["Freq:=", ["All"]],
                                ["X Component:=", "Freq", "Y Component:=", exprs], [])
    cands = [["re(S(Port1,Port1))", "im(S(Port1,Port1))"],
             ["re(S(FeedSheet_T1,FeedSheet_T1))", "im(S(FeedSheet_T1,FeedSheet_T1))"],
             ["re(S(Port1_T1,Port1_T1))", "im(S(Port1_T1,Port1_T1))"],
             ["re(Zt(Port1,Port1))", "im(Zt(Port1,Port1))"]]
    used = None
    for c in cands:
        try:
            mk(c)
            used = c
            P("report OK with %r" % (c,))
            break
        except Exception, e:
            P("report fail %r" % (c,))
    if used:
        outp = ANS + r"\whip35_S11.csv"
        for args in [("S11", outp), ("S11", outp, False)]:
            try:
                rep.ExportToFile(*args)
                P("exported %s" % outp)
                break
            except Exception, e:
                P("export fail %r : %r" % (args, e))
    proj.Save()
    P("WHIP35 FINAL DONE")

try:
    main()
except Exception, e:
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
