import fitz

d = fitz.open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\tandem.pdf")
for i in (0, 3):
    pix = d[i].get_pixmap(matrix=fitz.Matrix(2, 2))
    pix.save(rf"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\tandem_p{i+1}.png")
print("ok")
