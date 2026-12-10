# -*- coding: utf-8 -*-
import sys
LOG = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys\probe3.log"
def log(msg):
    f = open(LOG, "a")
    f.write(str(msg) + "\n")
    f.flush()
    f.close()
f = open(LOG, "w"); f.write("PROBE3\n"); f.close()
try:
    log("globals keys: %s" % str(sorted(globals().keys())))
    log("sys.modules aedt-ish: %s" % str([m for m in sys.modules.keys() if 'edt' in m.lower() or 'ansys' in m.lower() or 'script' in m.lower()]))
    try:
        import ScriptEnv
        log("ScriptEnv imported OK")
        ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
        log("Initialized OK")
        import __builtin__ as B
        log("builtins oDesktop? %s" % hasattr(B, 'oDesktop'))
    except Exception, e:
        log("ScriptEnv fail: %r" % (e,))
    log("after: globals keys: %s" % str(sorted(globals().keys())))
    try:
        od = globals().get('oDesktop')
        log("oDesktop in globals=%r" % (od,))
        if od is not None:
            log("version=%s" % od.GetVersion())
            log("licenses=%s" % str(od.GetLicenses()))
    except Exception, e:
        log("desktop use fail: %r" % (e,))
except Exception, e:
    import traceback
    log("FAIL %r" % (e,)); log(traceback.format_exc())
log("PROBE3 DONE")
