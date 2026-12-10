# -*- coding: utf-8 -*-
# Minimal HFSS probe: license + project/design creation, log to file.
import sys, os, traceback

LOG = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys\probe2.log"
OUT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys\probe.aedt"

def log(msg):
    f = open(LOG, "a")
    f.write(str(msg) + "\n")
    f.flush()
    f.close()

try:
    f = open(LOG, "w")
    f.write("PROBE2 START\n")
    f.close()

    log("python=%s" % sys.version)
    oDesktop = _GetDesktop()  # injected global
    log("desktop version=%s" % oDesktop.GetVersion())

    try:
        log("licenses=%s" % str(oDesktop.GetLicenses()))
    except Exception, e:
        log("GetLicenses failed: %r" % (e,))

    oProject = oDesktop.NewProject()
    oProject.SaveAs(OUT, True)
    log("new project saved: %s" % OUT)
    oProject.InsertDesign("HFSS", "probe", "DrivenModal", "")
    log("HFSS design inserted ok")
    oDesign = oProject.SetActiveDesign("probe")
    oEditor = oDesign.SetActiveEditor("3D Modeler")
    log("editor ok: %s" % oEditor.GetType())
    oEditor.CreateCylinder(
        ["NAME:CylinderParameters",
         "XCenter:=", "0mm", "YCenter:=", "0mm", "ZCenter:=", "1m",
         "Radius:=", "2mm", "Height:=", "2m", "WhichAxis:=", "Z",
         "NumSides:=", "0"], ["NAME:Attributes", "Name:=", "Cyl1", "Flags:=", "",
         "Color:=", "(143 175 143)", "Transparency:=", 0, "PartCoordinateSystem:=",
         "Global", "UDMId:=", "", "MaterialValue:=", "\"vacuum\"", "SurfaceMaterialValue:=",
         "\"\"", "SolveInside:=", True, "IsMaterialEditable:=", True,
         "UseMaterialAppearance:=", False, "IsLightweight:=", False])
    log("cylinder created ok")
    log("objects=%s" % oEditor.GetMatchedObjectName("*"))
    oProject.Save()
    log("PROBE2 OK")
except Exception, e:
    log("PROBE2 FAIL: %r" % (e,))
    log(traceback.format_exc())
