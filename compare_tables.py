import fitz

def compare():
    d1 = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf")
    d2 = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\Pages from Assertion 21-2.pdf")
    
    # Let's filter out worksheet words (e.g. coordinates in cols 2..5, or specific worksheet keywords)
    # We want to print all words in travel summary columns for both documents and compare page by page.
    
    def get_summary_words(page):
        words = page.get_text("words")
        clean_words = []
        for w in words:
            x0, y0, x1, y1, text, block_no, line_no, word_no = w
            # Check if it falls in Travel Summary columns
            x = x0
            col = -1
            if x < 145: col = 0
            elif 145 <= x < 200: col = 1
            elif 515 <= x < 545: col = 6
            elif 545 <= x < 610: col = 7
            elif 610 <= x < 645: col = 8
            elif 645 <= x < 685: col = 9
            elif 685 <= x: col = 10
            
            if col != -1 and y0 > 145: # skip headers
                clean_words.append({
                    "Text": text,
                    "X": x0,
                    "Y": y0,
                    "Col": col
                })
        clean_words.sort(key=lambda w: (w["Y"], w["X"]))
        return clean_words

    print("=== Page 0 Comparison ===")
    w_complex = get_summary_words(d1[0])
    w_assert = get_summary_words(d2[4]) # Page 5 of assertion
    print(f"Complex page 0 has {len(w_complex)} summary words")
    print(f"Assertion page 4 has {len(w_assert)} summary words")
    
    print("\n=== Page 1 Comparison ===")
    w_complex_p1 = get_summary_words(d1[1])
    w_assert_p1 = get_summary_words(d2[5]) # Page 6 of assertion
    print(f"Complex page 1 has {len(w_complex_p1)} summary words")
    print(f"Assertion page 5 has {len(w_assert_p1)} summary words")
    
    # Print the words of complex page 1
    print("\n--- Complex Page 1 Summary Words ---")
    for w in w_complex_p1:
        print(f"Col{w['Col']} (Y={w['Y']:.1f}): '{w['Text']}'")
        
    print("\n--- Assertion Page 5 Summary Words ---")
    for w in w_assert_p1:
         print(f"Col{w['Col']} (Y={w['Y']:.1f}): '{w['Text']}'")

    d1.close()
    d2.close()

if __name__ == '__main__':
    compare()
