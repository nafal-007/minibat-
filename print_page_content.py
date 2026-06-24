import fitz

def print_pages_comparison():
    doc1 = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf")
    doc2 = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\Pages from Assertion 21-2.pdf")
    
    print("=== complex.pdf Page 0 ===")
    print("Words:", len(doc1[0].get_text("words")))
    print("=== complex.pdf Page 1 ===")
    print("Words:", len(doc1[1].get_text("words")))
    
    print("=== Pages from Assertion 21-2.pdf Pages ===")
    for idx, page in enumerate(doc2):
        print(f"Page {idx}: words={len(page.get_text('words'))}")
        
    doc1.close()
    doc2.close()

print_pages_comparison()
