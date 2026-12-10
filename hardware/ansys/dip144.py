# -*- coding: utf-8 -*-
# dip144.aedt : half-wave horizontal dipole, 2 mm radius, 5 mm centre gap,
# lumped terminal port between the arm tips, radiation box, DrivenTerminal.
# Runs: (1) total length 0.99 m at 144.5/144.7/144.9 MHz, then (2) length sweep
#       0.93 ... 1.01 m at 144.7 MHz to find the resonant length.
import sys, os, traceback

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    PROJ = ANS + r"\dip144.aedt"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)
    proj = oDesktop.NewProject()
    proj.SaveAs(PROJ, True)
    proj.InsertDesign("HFSS", "dip144", "DrivenTerminal", "")
    des = proj.SetActiveDesign("dip144")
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

    setvar("Larm", "0.4925m")     # arm length; total = 2*Larm + 5 mm gap
    setvar("Rw", "0.002m")

    def geom():
        ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "-0.005m-Larm",
                           "YCenter:=", "0m", "ZCenter:=", "0m", "Radius:=", "Rw",
                           "Height:=", "Larm", "WhichAxis:=", "X", "NumSides:=", "0"],
                          attrs("Arm1", "\"pec\"", False))
        ed.CreateCylinder(["NAME:CylinderParameters", "XCenter:=", "0.005m",
                           "YCenter:=", "0m", "ZCenter:=", "0m", "Radius:=", "Rw",
                           "Height:=", "Larm", "WhichAxis:=", "X", "NumSides:=", "0"],
                          attrs("Arm2", "\"pec\"", False))
        # port sheet: plane y=0, x=-5..5 mm, z=-2..2 mm   (WhichAxis Y: Width->Z, Height->X)
        ed.CreateRectangle(["NAME:RectangleParameters", "IsCovered:=", True,
                            "XStart:=", "-0.005m", "YStart:=", "0m", "ZStart:=", "-0.002m",
                            "Width:=", "0.004m", "Height:=", "0.010m", "WhichAxis:=", "Y"],
                           attrs("PortSheet", "\"vacuum\"", True))
        # radiation box ~ +/- (0.9, 0.6, 0.6) m
        ed.CreateBox(["NAME:BoxParameters", "XPosition:=", "-0.9m", "YPosition:=", "-0.6m",
                      "ZPosition:=", "-0.6m", "XSize:=", "1.8m", "YSize:=", "1.2m",
                      "ZSize:=", "1.2m"], attrs("AirBox", "\"vacuum\"", True))
    geom()
    P("bbox=%r" % (list(ed.GetModelBoundingBox()),))

    bnd = des.GetModule("BoundarySetup")
    bnd.AssignRadiation(["NAME:Rad1", "Objects:=", ["AirBox"], "Faces:=", []])
    # terminal port between the two arms, arm1 is the reference conductor
    fid = list(ed.GetFaceIDs("PortSheet"))[0]
    bnd.AutoIdentifyPorts(["NAME:Faces", fid], False,
                          ["NAME:ReferenceConductors", "Arm1"], "Port1", True)
    P("exc=%r" % (list(bnd.GetExcitations()),))

    # mesh: resolve the wires (20 mm max), keep the air lambda-driven
    des.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:len_wire", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["Arm1", "Arm2"],
         "RestrictElem:=", False, "NumMaxElem:=", 200000,
         "RestrictLength:=", True, "MaxLength:=", "0.02m"])
    des.GetModule("MeshSetup").AssignLengthOp(
        ["NAME:len_port", "RefineInside:=", False, "Enabled:=", True,
         "Objects:=", ["PortSheet"],
         "RestrictElem:=", False, "NumMaxElem:=", 200000,
         "RestrictLength:=", True, "MaxLength:=", "0.002m"])

    setup = ["NAME:Setup1", "SolveType:=", "Single", "Frequency:=", "144.7MHz",
             "MaxDeltaS:=", 0.02, "MaximumPasses:=", 4, "MinimumPasses:=", 1,
             "MinimumConvergedPasses:=", 1, "PercentRefinement:=", 30,
             "IsEnabled:=", True, "BasisOrder:=", 1, "DoLambdaRefine:=", True,
             "DoMaterialLambda:=", True]
    des.GetModule("AnalysisSetup").InsertSetup("HfssDriven", list(setup))
    des.GetModule("AnalysisSetup").InsertFrequencySweep(
        "Setup1", ["NAME:Sweep1", "IsEnabled:=", True, "RangeType:=", "LinearCount",
                   "RangeStart:=", "144.5MHz", "RangeEnd:=", "144.9MHz", "RangeCount:=", 3,
                   "Type:=", "Discrete", "SaveFields:=", False, "SaveRadFields:=", False,
                   "GenerateSurfaceCurrent:=", False])
    proj.Save()

    # ---------------- main run: 0.99 m, 3 frequencies ----------------
    P("--- analyze L=0.99 m ---")
    des.Analyze("Setup1")
    P("analyze OK")
    proj.Save()

    rep = des.GetModule("ReportSetup")

    def try_report(name, cat, sol, exprs, ctx=None):
        for c in ([ctx] if ctx else [[]]):
            try:
                rep.CreateReport(name, cat, "Rectangular Plot", sol,
                                 ["Domain:=", "Sweep"], ["Freq:=", ["All"]],
                                 ["X Component:=", "Freq", "Y Component:=", exprs], c)
                P("report OK: %s / %s / %r" % (cat, sol, exprs))
                return True
            except Exception, e:
                P("report fail: %s / %s / %r" % (cat, sol, exprs))
        return False

    # S11 of the terminal port
    s_used = None
    for ex in [["re(S(Arm1_T1,Arm1_T1))", "im(S(Arm1_T1,Arm1_T1))"],
               ["re(S(Port1_T1,Port1_T1))", "im(S(Port1_T1,Port1_T1))"],
               ["re(S(Port1,Port1))", "im(S(Port1,Port1))"]]:
        try:
            rep.CreateReport("S11", "Modal Solution Data", "Rectangular Plot",
                             "Setup1 : Sweep1", ["Domain:=", "Sweep"], ["Freq:=", ["All"]],
                             ["X Component:=", "Freq", "Y Component:=", ex], [])
            s_used = ex
            P("S report OK %r" % (ex,))
            break
        except Exception, e:
            P("S report fail %r" % (ex,))
    if s_used:
        for out in [ANS + r"\dip144_S11.csv"]:
            try:
                rep.ExportToFile("S11", out)
                P("exported %s" % out)
            except Exception, e:
                P("export fail %r" % (e,))

    # gain / efficiency
    for cat in ["Antenna Parameters", "Far Fields"]:
        for exprs in (["PeakGain", "RadiationEfficiency"],
                      ["PeakRealizedGain", "RadiationEfficiency"]):
            if try_report("Gain", cat, "Setup1 : LastAdaptive", exprs):
                for out in [ANS + r"\dip144_gain.csv"]:
                    try:
                        rep.ExportToFile("Gain", out)
                        P("exported %s" % out)
                    except Exception, e:
                        P("gain export fail %r" % (e,))
                break
        else:
            continue
        break

    # ---------------- length sweep at 144.7 MHz ----------------
    P("--- length sweep ---")
    res = []
    for Larm in [0.4625, 0.4725, 0.4825, 0.4925, 0.5025]:
        try:
            setvar("Larm", "%sm" % Larm)
            des.Analyze("Setup1")
            rep2 = des.GetModule("ReportSetup")
            nm = "L%04d" % int(Larm * 10000)
            try:
                rep2.CreateReport(nm, "Modal Solution Data", "Rectangular Plot",
                                  "Setup1 : LastAdaptive", ["Domain:=", "Sweep"],
                                  ["Freq:=", ["144.7MHz"]],
                                  ["X Component:=", "Freq",
                                   "Y Component:=", ["re(S(Arm1_T1,Arm1_T1))",
                                                     "im(S(Arm1_T1,Arm1_T1))"]], [])
                outp = ANS + r"\%s.csv" % nm
                rep2.ExportToFile(nm, outp)
                P("lensweep %s exported Ltot=%.3f" % (nm, 2 * Larm + 0.005))
                res.append((2 * Larm + 0.005, outp))
            except Exception, e:
                P("lensweep report/export fail at Larm=%s : %r" % (Larm, e))
        except Exception, e:
            P("lensweep analyze fail at Larm=%s : %r" % (Larm, e))
    P("lensweep cases=%r" % (res,))
    proj.Save()
    P("DIP144 DONE")

try:
    main()
except Exception, e:
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
