# -*- coding: utf-8 -*-
# Probe #12: far-field gain / efficiency from the solved whip; check Fields report categories.
import sys

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)
    proj = oDesktop.OpenProject(ANS + r"\whip35.aedt")
    des = proj.SetActiveDesign("whip35")
    rep = des.GetModule("ReportSetup")

    for rtype in ["Fields", "Modal Solution Data", "Terminal Solution Data"]:
        for disp in ["Rectangular Plot", "3D Polar Plot"]:
            for sol in ["Setup1 : Sweep1", "Setup1 : LastAdaptive"]:
                for ctx in (["Context:=", "3D"],):
                    try:
                        c = rep.GetAllCategories(rtype, disp, sol, ctx)
                        P("cats %s/%s/%s -> %r" % (rtype, disp, sol, list(c))[:400])
                    except Exception, e:
                        P("cats %s/%s/%s fail %r" % (rtype, disp, sol, str(e)[:120]))

    # try gain reports
    cands = [
        ("Fields", "Far Fields", "Rectangular Plot", "Setup1 : LastAdaptive",
         ["Context:=", "3D"], ["Freq:=", ["3.55MHz"]],
         ["X Component:=", "Freq", "Y Component:=", ["GainTotal"]]),
        ("Fields", "Far Fields", "Rectangular Plot", "Setup1 : LastAdaptive",
         ["Context:=", "3D"], ["Freq:=", ["3.55MHz"]],
         ["X Component:=", "Phi", "Y Component:=", ["GainTotal"]]),
        ("Fields", "Antenna Parameters", "Rectangular Plot", "Setup1 : LastAdaptive",
         [], ["Freq:=", ["3.55MHz"]],
         ["X Component:=", "Freq", "Y Component:=", ["PeakGain", "RadiationEfficiency"]]),
    ]
    for rtype, cat, disp, sol, ctx, pts, yc in cands:
        try:
            rep.CreateReport("G_%s_%d" % (cat, len(str(yc))), rtype, disp, sol,
                             ctx if ctx else ["Context:=", "3D"], pts, yc, [])
            nm = "G_%s_%d" % (cat, len(str(yc)))
            d = str(rep.GetReportData(nm, True))
            P("REPORT %s/%s -> %s" % (rtype, cat, d[:900]))
        except Exception, e:
            P("REPORT %s/%s FAIL %r" % (rtype, cat, str(e)[:200]))
    proj.Save()
    P("PROBE12 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
