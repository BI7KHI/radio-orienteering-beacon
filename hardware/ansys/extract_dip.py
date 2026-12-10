# -*- coding: utf-8 -*-
# Extract numeric results from dip144.aedt via GetReportData / GetAntennaParameters.
import sys

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)
    proj = oDesktop.OpenProject(ANS + r"\dip144.aedt")
    des = proj.SetActiveDesign("dip144")
    rep = des.GetModule("ReportSetup")
    sol = des.GetModule("Solutions")

    for name in ["S11", "Gain"]:
        try:
            data = rep.GetReportData(name, True)
            P("%s data len=%d" % (name, len(str(data))))
            out = ANS + r"\dip144_%s.txt" % name
            f = open(out, "w")
            f.write(str(data))
            f.close()
            P("wrote %s" % out)
        except Exception, e:
            P("%s GetReportData fail %r" % (name, e))

    # antenna parameters (peak gain, efficiency, ...) for the adaptive solution
    try:
        ap = sol.GetAntennaParameters("Setup1 : LastAdaptive")
        P("AntennaParameters len=%d" % len(str(ap)))
        out = ANS + r"\dip144_antpar.txt"
        f = open(out, "w")
        f.write(str(ap))
        f.close()
        P("wrote %s" % out)
    except Exception, e:
        P("GetAntennaParameters fail %r" % (e,))

    # terminal solution data (port impedance available here)
    for expr in ["S(Arm1_T1,Arm1_T1)", "Zt(Arm1_T1)", "re(S(Arm1_T1,Arm1_T1))"]:
        try:
            d = rep.GetSolutionDataPerVariation(
                "Terminal Solution Data", "Setup1 : Sweep1",
                ["Domain:=", "Sweep"], ["Freq:=", ["All"]], [expr])
            P("GSD %s -> len=%d" % (expr, len(str(d))))
            out = ANS + r"\dip144_gsd_%s.txt" % expr.replace("(", "_").replace(")", "").replace(",", "_")
            f = open(out, "w")
            f.write(str(d))
            f.close()
            break
        except Exception, e:
            P("GSD %s fail %r" % (expr, e))
    proj.Save()
    P("EXTRACT DIP DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
