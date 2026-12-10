# -*- coding: utf-8 -*-
# Probe #9: discover valid report quantities and create a working trace.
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
            s = str(r)
            P("%s -> %s" % (lbl, s[:1200]))
            return r
        except Exception, e:
            P("%s FAIL %r" % (lbl, e))
            return None

    cats = show("GetAllCategories(Terminal,Rectangular,Sweep1)", lambda: rep.GetAllCategories(
        "Terminal Solution Data", "Rectangular Plot", "Setup1 : Sweep1", ["Domain:=", "Sweep"]))
    if cats:
        for c in cats:
            if "Port" in str(c) or "S" in str(c):
                show("quantities(%s)" % c, lambda: rep.GetAllQuantities(
                    "Terminal Solution Data", "Rectangular Plot", "Setup1 : Sweep1",
                    ["Domain:=", "Sweep"], c))
    show("GetAvailableSolutions", lambda: rep.GetAvailableSolutions("Terminal Solution Data",
                                                                   "Rectangular Plot"))

    # create a terminal-data report with explicit traces
    def mk():
        return rep.CreateReport("S11t", "Terminal Solution Data", "Rectangular Plot",
                                "Setup1 : Sweep1", ["Domain:=", "Sweep"],
                                ["Freq:=", ["All"]],
                                ["X Component:=", "Freq",
                                 "Y Component:=", ["re(S(PortSheet_T1,PortSheet_T1))",
                                                   "im(S(PortSheet_T1,PortSheet_T1))"]], [])
    show("CreateReport terminal S", mk)
    show("GetReportData(S11t)", lambda: rep.GetReportData("S11t", True))

    # try GetSolutionDataPerVariation with empty context list
    for ctx, pts in [([], ["Freq:=", ["All"]]),
                     (["Domain:=", "Sweep"], ["Freq:=", ["All"]])]:
        show("GSD ctx=%r" % (ctx,), lambda ctx=ctx, pts=pts: rep.GetSolutionDataPerVariation(
            "Terminal Solution Data", "Setup1 : Sweep1", ctx, pts,
            ["S(Arm1_T1,Arm1_T1)"]))

    sol = des.GetModule("Solutions")
    for setup in ["Setup1 : LastAdaptive", "Setup1 : AdaptivePass", "Setup1 : Sweep1"]:
        show("GetAntennaParameters(%r)" % setup, lambda setup=setup: sol.GetAntennaParameters(setup))
    proj.Save()
    P("PROBE9 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
