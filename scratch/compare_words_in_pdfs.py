import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p21_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21.pdf"
    p7_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf"
    
    doc_p21 = fitz.open(p21_path)
    doc_p7 = fitz.open(p7_path)
    
    words_p21 = doc_p21[1].get_text("words")
    words_p7 = doc_p7[0].get_text("words")
    
    print(f"proj 21 page 1 words: {len(words_p21)}")
    print(f"ASSERSION 21 7TH PAGE page 0 words: {len(words_p7)}")
    
    # compare them
    min_len = min(len(words_p21), len(words_p7))
    mismatches = 0
    for idx in range(min_len):
        w21 = words_p21[idx]
        w7 = words_p7[idx]
        if w21[4] != w7[4] or abs(w21[0]-w7[0]) > 0.1 or abs(w21[1]-w7[1]) > 0.1:
            print(f"Mismatch at index {idx}:")
            print(f"  proj 21: ({w21[0]:.2f}, {w21[1]:.2f}, {w21[2]:.2f}, {w21[3]:.2f}) -> {repr(w21[4])}")
            print(f"  p7:      ({w7[0]:.2f}, {w7[1]:.2f}, {w7[2]:.2f}, {w7[3]:.2f}) -> {repr(w7[4])}")
            mismatches += 1
            if mismatches > 5:
                break
                
    doc_p21.close()
    doc_p7.close()

if __name__ == '__main__':
    main()
