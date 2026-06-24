import fitz

def search_value():
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\Pages from Assertion 21-2.pdf")
    for i, page in enumerate(doc):
        text = page.get_text("text")
        if "1053.74" in text:
            print(f"Found 1053.74 on page {i} of Pages from Assertion 21-2.pdf")
    doc.close()

search_value()
