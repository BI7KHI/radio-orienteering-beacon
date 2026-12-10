# -*- coding: utf-8 -*-
# whip35.aedt  : 8 m base-loaded telescopic whip over 20 m PEC ground plane.
# Solution type: DrivenTerminal (terminal lumped port referenced to the PEC ground).
# Coil at z=1.28..1.32 m as equivalent series impedance sheet (impedance boundary).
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
    proj.InsertDesign("HFSS", "whip35", "DrivenTerminal", "")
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
    setvar("Xcoil", "2*pi*3.55e6*Lcoil/10")
    setvar("Rsh", "Rcoil/10")

    ed.CreateCircle(["NAME:CircleParameters", "IsCovered:=", True, "XCenter:=", "0m",
                     "YCenter:=", "0m", "ZCenter:=", "0m", "Radius:=", "20.0m",
                     "WhichAxis:=", "Z", "NumSegments:=", "0"],
                    attrs("Ground", "\"pec\"", False))
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                       "ZCenter:=", "0.30m", "Radius:=", "0.002m", "Height:=", "0.98m",
                       "WhichAxis:=", "Z", "NumSides:=", "0"],
                      attrs("WhipLower", "\"pec\"", False))
    ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0m", "YCenter:=", "0m",
                       "ZCenter:=", "1.32m", "Radius:=", "0.002m", "Height:=", "6.98m",
                       "WhichAxis:=", "Z", "NumSides:=", "0"],
                      attrs("WhipUpper", "\"pec\"", False))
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
    bnd.AssignPerfectE(["NAME:GroundPEC", "Objects:=", ["Ground"], "Faces:=", [], "InfGroundPlane:=", False])
    bnd.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])
    bnd.AssignImpedance(["NAME:CoilRLC", "Objects:=", ["CoilSheet"], "Faces:=", [],
                         "IsInternal:=", True,
                         "Resistance:=", "Rsh", "Reactance:=", "Xcoil"])
    fid = list(ed.GetFaceIDs("FeedSheet"))[0]
    bnd.AutoIdentifyPorts(["NAME:Faces", fid], False,
                          ["NAME:ReferenceConductors", "Ground"], "Port1", True)
    P("exc=%r" % (list(bnd.GetExcitations()),))

    des.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:len_cond", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["WhipLower", "WhipUpper"],
         "RestrictElem:=", False, "NumMaxElem:=", 100000,
         "RestrictLength:=", True, "MaxLength:=", "1m"])
    des.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:len_port", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["FeedSheet", "CoilSheet"],
         "RestrictElem:=", False, "NumMaxElem:=", 200000,
         "RestrictLength:=", True, "MaxLength:=", "0.001m"])

    setup = ["NAME:Setup1", "SolveType:=", "Single", "Frequency:=", "3.55MHz",
             "MaxDeltaS:=", 0.02, "MaximumPasses:=", 2, "MinimumPasses:=", 1,
             "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 30,
             "IsEnabled:=", True, "BasisOrder:=", 1, "DoLambdaRefine:=", True,
             "DoMaterialLambda:=", True]
    try:
        des.GetModule("AnalysisSetup").InsertSetup("HfssDriven", list(setup))
        P("setup HfssDriven OK")
    except Exception, e:
        P("setup HfssDriven fail %r" % (e,))
        des.GetModule("AnalysisSetup").InsertSetup("HfssDrivenTerminal", list(setup))
        P("setup HfssDrivenTerminal OK")
    des.GetModule("AnalysisSetup").InsertFrequencySweep(
        "Setup1", ["NAME:Sweep1", "IsEnabled:=", True, "RangeType:=", "LinearCount",
                   "RangeStart:=", "3.51MHz", "RangeEnd:=", "3.60MHz", "RangeCount:=", 10,
                   "Type:=", "Discrete", "SaveFields:=", False, "SaveRadFields:=", False,
                   "GenerateSurfaceCurrent:=", False])
    proj.Save()
    P("--- analyze ---")
    des.Analyze("Setup1")
    P("analyze OK")
    proj.Save()

    rep = des.GetModule("ReportSetup")
    used = None
    for ex in [["re(S(FeedSheet_T1,FeedSheet_T1))", "im(S(FeedSheet_T1,FeedSheet_T1))"],
               ["re(S(Port1_T1,Port1_T1))", "im(S(Port1_T1,Port1_T1))"],
               ["re(S(Port1,Port1))", "im(S(Port1,Port1))"]]:
        try:
            rep.CreateReport("S11", "Modal Solution Data", "Rectangular Plot",
                             "Setup1 : Sweep1", ["Domain:=", "Sweep"], ["Freq:=", ["All"]],
                             ["X Component:=", "Freq", "Y Component:=", ex], [])
            used = ex
            P("report OK %r" % (ex,))
            break
        except Exception, e:
            P("report fail %r" % (ex,))
    if used:
        outp = ANS + r"\whip35_S11.csv"
        try:
            rep.ExportToFile("S11", outp)
            P("exported %s" % outp)
        except Exception, e:
            P("export1 fail %r" % (e,))
            try:
                rep.ExportToFile("S11", outp, False)
                P("exported2 %s" % outp)
            except Exception, e2:
                P("export2 fail %r" % (e2,))
    proj.Save()
    P("WHIP35 DT DONE")

try:
    main()
except Exception, e:
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())


