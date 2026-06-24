import fitz

def render():
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf")
    page = doc[0]
    pix = page.get_pixmap()
    pix.save("complex_page_0.png")
    
    page1 = doc[1]
    pix1 = page1.get_pixmap()
    pix1.save("complex_page_1.png")
    doc.close()

render()
