from PIL import Image

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\stockton_sch.jpg"
im = Image.open(p)
im.crop((260, 70, 500, 310)).resize((960, 960)).save(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\stockton_crop2.png")
