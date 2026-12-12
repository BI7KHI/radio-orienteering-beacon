from PIL import Image

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\tandem_fig2.png"
im = Image.open(p)
im.crop((700, 100, 1530, 620)).resize((1660, 1040)).save(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\tandem_right.png")
