# -*- coding: utf-8 -*-
# Probe #7: find a working way to get numeric report data out of the solved dipole.
import sys, os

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

    # enumerate methods
    try:
        ms = [m for m in dir(rep) if not m.startswith("_")]
        P("ReportSetup methods: %r" % (ms,))
    except Exception, e:
        P("dir(rep) fail %r" % (e,))

    # report names present
    try:
        P("reports=%r" % (list(rep.GetChildNames()),))
    except Exception, e:
        P("GetChildNames fail %r" % (e,))

    # export attempts
    tries = [
        ("2arg fwd", lambda: rep.ExportToFile("S11", ANS + "/dip_x1.csv")),
        ("2arg bs", lambda: rep.ExportToFile("S11", ANS + "\\dip_x2.csv")),
        ("3arg", lambda: rep.ExportToFile("S11", ANS + "\\dip_x3.csv", False)),
        ("4arg", lambda: rep.ExportToFile("S11", ANS + "\\dip_x4.csv", False, False)),
        ("2arg txt", lambda: rep.ExportToFile("S11", ANS + "\\dip_x5.txt")),
    ]
    for lbl, fn in tries:
        try:
            fn()
            P("export %s returned" % lbl)
        except Exception, e:
            P("export %s FAIL %r" % (lbl, e))
    P("dir now: %r" % ([f for f in os.listdir(ANS) if f.startswith("dip_x")],))

    # try to pull numeric data via report data APIs
    for meth in ["GetReportData", "GetSolutionData", "GetValue"]:
        if hasattr(rep, meth):
            P("has method %s" % meth)
    # try GetSolutionData on the design module
    solmod = des.GetModule("Solutions")
    try:
        P("Solutions methods: %r" % ([m for m in dir(solmod) if not m.startswith("_")],))
    except Exception, e:
        P("dir(solmod) fail %r" % (e,))
    proj.Save()
    P("PROBE7 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
