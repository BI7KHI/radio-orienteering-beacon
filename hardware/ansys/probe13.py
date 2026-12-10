# -*- coding: utf-8 -*-
import sys
def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass
def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    oDesktop = globals().get("oDesktop")
    p = oDesktop.OpenProject(ANS + r"\dip144.aedt")
    des = p.SetActiveDesign("dip144")
    ed = des.SetActiveEditor("3D Modeler")
    P("objects=%r" % (list(ed.GetMatchedObjectName("*")),))
    for nm in ["Region", "AirBox", "Arm1", "Arm2", "PortSheet"]:
        try:
            P("%s material=%r" % (nm, ed.GetPropertyValue("Geometry3DAttributeTab", nm, "Material")))
        except Exception, e:
            P("%s material fail %r" % (nm, str(e)[:120]))
    P("DONE")
try: main()
except Exception, e:
    P("FAIL %r" % (e,))
