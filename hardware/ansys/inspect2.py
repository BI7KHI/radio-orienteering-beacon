# -*- coding: utf-8 -*-
import sys
def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass
def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)
    for fn in ["_ref_ris.aedt", "_ref_dip.aedt"]:
        path = ANS + "\\" + fn
        proj = oDesktop.OpenProject(path)
        names = [d.GetName() for d in proj.GetDesigns()]
        P("%s -> %r" % (fn, names))
        for dn in names:
            des = proj.SetActiveDesign(dn)
            try:
                bnd = des.GetModule("BoundarySetup")
            except Exception, e:
                P("  no boundary module in %s: %r" % (dn, e)); continue
            b = list(bnd.GetBoundaries()); e2 = list(bnd.GetExcitations())
            P("  design %s boundaries=%r exc=%r" % (dn, b[:8], e2[:8]))
            for n in b[:4]:
                try: P("   GET %r -> %r" % (n, bnd.GetAssignment(n)))
                except Exception, ex: P("   GET %r fail %r" % (n, ex))
            for n in e2[:2]:
                try: P("   GETEXC %r -> %r" % (n, bnd.GetAssignment(n)))
                except Exception, ex: P("   GETEXC %r fail %r" % (n, ex))
        proj.Close()
    P("DONE2")
try: main()
except Exception, e:
    import traceback; P("FAIL %r" % (e,)); P(traceback.format_exc())
