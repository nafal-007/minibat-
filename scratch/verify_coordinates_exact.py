import fitz
import sys

def main():
    orig_path = r"new pdf\LAST 6_original.pdf"
    tagged_path = r"new pdf\LAST 6.pdf"
    
    doc_orig = fitz.open(orig_path)
    doc_tagged = fitz.open(tagged_path)
    
    mismatch_count = 0
    tolerance = 1.0  # Allow up to 1.0 point tolerance due to floating point rounding in matrices
    
    print("=== Comparing word coordinates between Original and Tagged PDFs ===")
    for p_idx in range(len(doc_orig)):
        words_orig = doc_orig[p_idx].get_text("words")
        words_tagged = doc_tagged[p_idx].get_text("words")
        
        if len(words_orig) != len(words_tagged):
            print(f"ERROR: Word count mismatch on Page {p_idx}! Original={len(words_orig)}, Tagged={len(words_tagged)}")
            mismatch_count += 1
            continue
            
        page_mismatches = 0
        for idx in range(len(words_orig)):
            w_o = words_orig[idx]
            w_t = words_tagged[idx]
            
            # Check text string identity
            if w_o[4] != w_t[4]:
                print(f"  Page {p_idx} Word {idx} Text Mismatch: Original='{w_o[4]}', Tagged='{w_t[4]}'")
                page_mismatches += 1
                continue
                
            # Check coordinate differences
            dx0 = abs(w_o[0] - w_t[0])
            dy0 = abs(w_o[1] - w_t[1])
            dx1 = abs(w_o[2] - w_t[2])
            dy1 = abs(w_o[3] - w_t[3])
            
            if dx0 > tolerance or dy0 > tolerance or dx1 > tolerance or dy1 > tolerance:
                page_mismatches += 1
                if page_mismatches <= 5:
                    print(f"  Page {p_idx} Word {idx} ('{w_o[4]}') Coordinate Shift:")
                    print(f"    Original: ({w_o[0]:.2f}, {w_o[1]:.2f}, {w_o[2]:.2f}, {w_o[3]:.2f})")
                    print(f"    Tagged:   ({w_t[0]:.2f}, {w_t[1]:.2f}, {w_t[2]:.2f}, {w_t[3]:.2f})")
                    print(f"    Diffs:    ({dx0:.2f}, {dy0:.2f}, {dx1:.2f}, {dy1:.2f})")
                    
        if page_mismatches > 0:
            print(f"Page {p_idx} had {page_mismatches} words with shifted coordinates.")
            mismatch_count += page_mismatches
        else:
            print(f"Page {p_idx} passed coordinate verification perfectly.")
            
    doc_orig.close()
    doc_tagged.close()
    
    if mismatch_count > 0:
        print(f"FAIL: A total of {mismatch_count} mismatches found.")
        sys.exit(1)
    else:
        print("SUCCESS: Word positioning matches original PDF perfectly on all pages!")

if __name__ == '__main__':
    main()
