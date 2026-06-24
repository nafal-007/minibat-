import fitz

doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf")
print("Search results:")
print("Robb:", doc[0].search_for("Robb"))
print("Liguori:", doc[0].search_for("Liguori"))
print("All text:")
print(doc[0].get_text())
doc.close()
