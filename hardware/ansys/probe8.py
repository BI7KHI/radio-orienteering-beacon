# -*- coding: utf-8 -*-
# Probe #8: pull numeric data with GetReportData / GetSolutionDataPerVariation / ExportReportDataToFile.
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

    def show(lbl, fn):
        try:
            r = fn()
            P("%s -> %r" % (lbl, r))
        except Exception, e:
            P("%s FAIL %r" % (lbl, e))

    show("GetReportData(S11)", lambda: rep.GetReportData("S11"))
    show("GetReportData(S11,[])", lambda: rep.GetReportData("S11", []))
    show("GetSolutionDataPerVariation", lambda: rep.GetSolutionDataPerVariation(
        "Modal Solution Data", "Setup1 : Sweep1", ["Domain:=", "Sweep"], ["Freq:=", ["All"]]))
    show("ExportReportDataToFile", lambda: rep.ExportReportDataToFile("S11", ANS + r"\dip_rd.csv"))
    show("ExportTableToFile", lambda: rep.ExportTableToFile("S11", ANS + r"\dip_tb.csv"))
    sol = des.GetModule("Solutions")
    show("GetAntennaParameters", lambda: sol.GetAntennaParameters(
        "Setup1 : LastAdaptive", ["Freq:=", ["144.7MHz"]]))
    show("GetValidISolutionList", lambda: sol.GetValidISolutionList())
    show("GetAllCategories", lambda: rep.GetAllCategories())
    show("GetAvailableReportTypes", lambda: rep.GetAvailableReportTypes())
    proj.Save()
    P("PROBE8 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
