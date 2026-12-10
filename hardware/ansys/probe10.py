# -*- coding: utf-8 -*-
# Probe #10: dipole port diagnostics - VSWR / Zo / S, geometry check.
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
    ed = des.SetActiveEditor("3D Modeler")
    rep = des.GetModule("ReportSetup")
    sol = des.GetModule("Solutions")

    # geometry sanity: object bounding boxes via vertex lists is unreliable for
    # cylinders, so read the model bbox is not enough; print object names + faces
    for nm in ["Arm1", "Arm2", "PortSheet"]:
        try:
            P("%s faces=%r edges=%r" % (nm, list(ed.GetFaceIDs(nm)),
                                        len(list(ed.GetEdgeIDsFromObject(nm)))))
        except Exception, e:
            P("%s fail %r" % (nm, e))

    def mkrep(name, exprs, qtype="Terminal Solution Data"):
        return rep.CreateReport(name, qtype, "Rectangular Plot", "Setup1 : Sweep1",
                                ["Domain:=", "Sweep"], ["Freq:=", ["All"]],
                                ["X Component:=", "Freq", "Y Component:=", exprs], [])

    def dump(label, exprs):
        try:
            mkrep(label, exprs)
            d = rep.GetReportData(label, True)
            P("%s -> %s" % (label, str(d)[:1000]))
        except Exception, e:
            P("%s FAIL %r" % (label, e))

    dump("V1", ["St(PortSheet_T1,PortSheet_T1)"])
    dump("V2", ["VSWRt(PortSheet_T1)"])
    dump("V3", ["Zot(PortSheet_T1,PortSheet_T1)"])
    dump("V4", ["mag(S(PortSheet_T1,PortSheet_T1))", "ang_deg(S(PortSheet_T1,PortSheet_T1))"])
    dump("V5", ["re(Zt(PortSheet_T1,PortSheet_T1))", "im(Zt(PortSheet_T1,PortSheet_T1))"])
    try:
        P("sources=%r" % (list(sol.GetAllSources()),))
        P("active=%r" % (list(sol.GetAllActiveSources()),))
    except Exception, e:
        P("sources fail %r" % (e,))
    proj.Save()
    P("PROBE10 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
