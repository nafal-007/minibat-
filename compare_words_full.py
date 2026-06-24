import fitz
import sys
import collections

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    doc1 = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\FULL PDF.pdf")
    doc2 = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\FULL PDF_tagged.pdf")
    
    print(f"Original pages: {len(doc1)}, Tagged pages: {len(doc2)}")
    if len(doc1) != len(doc2):
        print("ERROR: Page counts differ!")
        return
        
    failures = 0
    for page_idx in range(len(doc1)):
        # We want to ignore any words that standard tagging replaces, or check if they match.
        # Note: we replaced "≠" with "\xb9" (for Symbol font formatting).
        # Let's clean words to normalize this change when comparing.
        words1 = [w[4] for w in doc1[page_idx].get_text("words")]
        words2 = [w[4] for w in doc2[page_idx].get_text("words")]
        
        # Sort and compare
        w1_sorted = sorted(words1)
        w2_sorted = sorted(words2)
        
        if w1_sorted == w2_sorted:
            print(f"Page {page_idx:02d}: Identical word set (count: {len(words1)})")
        else:
            print(f"Page {page_idx:02d}: Word sets DIFFER!")
            failures += 1
            c1 = collections.Counter(words1)
            c2 = collections.Counter(words2)
            diff1 = c1 - c2
            diff2 = c2 - c1
            if diff1:
                print("  Only in original:", dict(diff1))
            if diff2:
                print("  Only in tagged:  ", dict(diff2))
                
    if failures == 0:
        print("\nSUCCESS: 100% visible text fidelity across all pages!")
    else:
        print(f"\nFAILURE: {failures} pages had text mismatches.")
        
    doc1.close()
    doc2.close()

if __name__ == '__main__':
    main()
