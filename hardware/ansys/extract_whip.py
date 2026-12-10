# -*- coding: utf-8 -*-
# Extract whip35 results with the correct Terminal Solution Data quantities.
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

    cats = rep.GetAllCategories("Terminal Solution Data", "Rectangular Plot",
                                "Setup1 : Sweep1", ["Domain:=", "Sweep"])
    P("cats=%r" % (list(cats),))
    for c in cats:
        try:
            q = rep.GetAllQuantities("Terminal Solution Data", "Rectangular Plot",
                                     "Setup1 : Sweep1", ["Domain:=", "Sweep"], c)
            P("  %s -> %r" % (c, list(q)))
        except Exception, e:
            P("  %s qty fail %r" % (c, e))

    def dump(label, exprs):
        try:
            rep.CreateReport(label, "Terminal Solution Data", "Rectangular Plot",
                             "Setup1 : Sweep1", ["Domain:=", "Sweep"],
                             ["Freq:=", ["All"]],
                             ["X Component:=", "Freq", "Y Component:=", exprs], [])
            d = rep.GetReportData(label, True)
            s = str(d)
            P("%s len=%d" % (label, len(s)))
            f = open(ANS + r"\%s.txt" % label, "w")
            f.write(s)
            f.close()
            return s
        except Exception, e:
            P("%s FAIL %r" % (label, e))
            return None

    dump("wZt", ["re(Zt(FeedSheet_T1,FeedSheet_T1))", "im(Zt(FeedSheet_T1,FeedSheet_T1))"])
    dump("wVswr", ["VSWRt(FeedSheet_T1)"])
    dump("wS", ["St(FeedSheet_T1,FeedSheet_T1)"])
    dump("wZo", ["Zot(FeedSheet_T1,FeedSheet_T1)"])
    proj.Save()
    P("EXTRACT WHIP DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
