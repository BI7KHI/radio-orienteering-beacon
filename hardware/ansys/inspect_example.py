# -*- coding: utf-8 -*-
# Learn exact property-list format by reading it back from ANSYS example projects.
import sys, shutil

def P(m):
    print("## %s" % m)
    try: sys.stdout.flush()
    except: pass

def main():
    ANS = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys"
    oDesktop = globals().get("oDesktop")
    oDesktop.ClearMessages("", "", 2)

    src_ris = r"D:\Program Files\ANSYS Inc\v252\AnsysEM\Examples\HFSS\Metamaterial\Dipole_On_RIS.aedt"
    src_dip = r"D:\Program Files\ANSYS Inc\v252\AnsysEM\Examples\HFSS\Antennas\planar_flared_dipole_array.aedt"
    dst_ris = ANS + r"\_ref_ris.aedt"
    dst_dip = ANS + r"\_ref_dip.aedt"
    shutil.copyfile(src_ris, dst_ris)
    shutil.copyfile(src_dip, dst_dip)

    def inspect(path, want_kinds, maxn=3):
        proj = oDesktop.OpenProject(path)
        designs = list(proj.GetDesigns())
        P("%s designs=%r" % (path.split("\\")[-1], designs))
        for dn in designs:
            try:
                des = proj.SetActiveDesign(dn)
            except Exception, e:
                continue
            try:
                bnd = des.GetModule("BoundarySetup")
                names = list(bnd.GetBoundaries())
            except Exception, e:
                continue
            hits = [n for n in names if n in want_kinds]
            for n in hits[:maxn]:
                try:
                    P("  GetAssignment(%r) = %r" % (n, bnd.GetAssignment(n)))
                except Exception, e:
                    P("  GetAssignment(%r) fail %r" % (n, e))
            # ports / excitations
            try:
                excs = list(bnd.GetExcitations())
                P("  excitations=%r" % (excs[:6],))
                for n in excs[:2]:
                    try:
                        P("  GetExc(%r)=%r" % (n, bnd.GetAssignment(n)))
                    except Exception, e:
                        P("  GetExc(%r) fail %r" % (n, e))
            except Exception, e:
                P("  exc fail %r" % (e,))
            break
        return proj

    inspect(dst_ris, ["LumpR_OK", "capa2", "LumpL_OK"])
    inspect(dst_dip, [])
    P("INSPECT DONE")

try:
    main()
except Exception, e:
    import traceback
    P("MAIN FAIL %r" % (e,))
    P(traceback.format_exc())
