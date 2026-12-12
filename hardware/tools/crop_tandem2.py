from PIL import Image

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\tandem_fig2.png"
im = Image.open(p)
im.crop((100, 100, 1050, 520)).resize((1900, 840)).save(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\tandem_top.png")
