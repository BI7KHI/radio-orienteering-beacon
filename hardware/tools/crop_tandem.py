from PIL import Image

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\tandem_fig2.png"
im = Image.open(p)
im.crop((150, 400, 900, 800)).resize((1500, 800)).save(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\tandem_zoom.png")
