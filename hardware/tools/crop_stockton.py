from PIL import Image

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\stockton_sch.jpg"
im = Image.open(p)
# crop transformer area
im.crop((180, 60, 620, 340)).resize((880, 560)).save(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\stockton_crop.png")
print(im.size)
