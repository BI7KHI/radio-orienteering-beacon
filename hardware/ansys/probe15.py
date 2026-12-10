# -*- coding: utf-8 -*-
# Probe #15: check/enable port post processing; try a port sheet that overlaps the arms.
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
    sol = des.GetModule("Solutions")
    for s in ["Setup1", "Setup1 : LastAdaptive", "Setup1 : Sweep1"]:
        try:
            P("GetIncludePortPostProcessing(%r)=%r" % (s, sol.GetIncludePortPostProcessing(s)))
        except Exception, e:
            P("GI(%r) fail %r" % (s, str(e)[:120]))
    for s in ["Setup1", "Setup1 : LastAdaptive"]:
        try:
            P("GetTerminalExcitationType(%r)=%r" % (s, sol.GetTerminalExcitationType(s)))
        except Exception, e:
            P("GTET(%r) fail %r" % (s, str(e)[:120]))
    try:
        P("sources=%r active=%r" % (list(sol.GetAllSources()), list(sol.GetAllActiveSources())))
        P("magnitudes=%r" % (sol.GetAllSourceMagnitudes(),))
        P("phases=%r" % (sol.GetAllSourcePhases(),))
        P("scaling=%r" % (sol.GetExcitationScaling(),))
    except Exception, e:
        P("src fail %r" % (str(e)[:150]))

    # try setting include port post processing on
    try:
        r = sol.SetIncludePortPostProcessing("Setup1 : LastAdaptive", True)
        P("SetIncludePortPostProcessing -> %r" % (r,))
    except Exception, e:
        P("SetIncludePortPostProcessing fail %r" % (str(e)[:200]))
    try:
        r = sol.SetIncludePortPostProcessing("Setup1", True)
        P("SetIncludePortPostProcessing(Setup1) -> %r" % (r,))
    except Exception, e:
        P("SetIPP2 fail %r" % (str(e)[:200]))
    proj.Save()
    P("PROBE15 DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
