import fitz

d = fitz.open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\tandem.pdf")
for i in (1, 2):
    pix = d[i].get_pixmap(matrix=fitz.Matrix(2.5, 2.5))
    pix.save(rf"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\tandem_fig{i+1}.png")
print("ok")
