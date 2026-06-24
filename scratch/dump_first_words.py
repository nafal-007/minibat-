import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    orig_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf"
    tagged_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE_tagged.pdf"
    
    doc_orig = fitz.open(orig_path)
    doc_new = fitz.open(tagged_path)
    
    words_orig = doc_orig[0].get_text("words")
    words_new = doc_new[0].get_text("words")
    
    print("=== ORIGINAL FIRST 30 WORDS ===")
    for idx, w in enumerate(words_orig[:30]):
        print(f"Index {idx}: ({w[0]:.2f}, {w[1]:.2f}) -> {repr(w[4])}")
        
    print("\n=== TAGGED FIRST 30 WORDS ===")
    for idx, w in enumerate(words_new[:30]):
        print(f"Index {idx}: ({w[0]:.2f}, {w[1]:.2f}) -> {repr(w[4])}")
        
    doc_orig.close()
    doc_new.close()

if __name__ == '__main__':
    main()
