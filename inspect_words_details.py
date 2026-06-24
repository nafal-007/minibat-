import fitz

def print_words_details():
    complex_doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf")
    p21_2_doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\Pages from Assertion 21-2.pdf")
    
    print("=== complex.pdf Page 0 ===")
    p0_words = complex_doc[0].get_text("words")
    for w in p0_words[:20]:
        print(f"X0={w[0]:.2f}, Y0={w[1]:.2f}, Text='{w[4]}'")
        
    print("\n=== Pages from Assertion 21-2.pdf Page 4 ===")
    p4_words = p21_2_doc[4].get_text("words")
    for w in p4_words[:20]:
        print(f"X0={w[0]:.2f}, Y0={w[1]:.2f}, Text='{w[4]}'")
        
    print("\n=== Pages from Assertion 21-2.pdf Page 5 ===")
    p5_words = p21_2_doc[5].get_text("words")
    for w in p5_words[:20]:
        print(f"X0={w[0]:.2f}, Y0={w[1]:.2f}, Text='{w[4]}'")
        
    complex_doc.close()
    p21_2_doc.close()

print_words_details()
