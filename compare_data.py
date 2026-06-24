import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    doc1 = fitz.open(r"new pdf\18-20_original.pdf")
    doc2 = fitz.open(r"new pdf\18-20_tagged.pdf")
    
    print(f"Original pages: {len(doc1)}, Tagged pages: {len(doc2)}")
    
    for page_idx in range(len(doc1)):
        words1 = [w[4] for w in doc1[page_idx].get_text("words")]
        words2 = [w[4] for w in doc2[page_idx].get_text("words")]
        
        print(f"\n--- Page {page_idx} ---")
        print(f"Original word count: {len(words1)}")
        print(f"Tagged word count: {len(words2)}")
        
        w1_sorted = sorted(words1)
        w2_sorted = sorted(words2)
        
        if w1_sorted == w2_sorted:
            print(f"SUCCESS: Page {page_idx} word set is identical!")
        else:
            print(f"WARNING: Page {page_idx} word sets are different!")
            import collections
            c1 = collections.Counter(words1)
            c2 = collections.Counter(words2)
            diff1 = c1 - c2
            diff2 = c2 - c1
            if diff1:
                print("Only in original:", diff1)
            if diff2:
                print("Only in tagged:", diff2)

if __name__ == '__main__':
    main()
