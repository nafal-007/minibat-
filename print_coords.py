import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    doc = fitz.open(pdf_path)
    page = doc[0]
    
    print("=== WORDS AND BOUNDING BOXES FOR PAGE 0 ===")
    words = page.get_text("words")
    for i, w in enumerate(words):
        # w: (x0, y0, x1, y1, "text", block_no, line_no, word_no)
        print(f"Word {i:03d}: bbox=({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}, {w[3]:.2f}) | Text={w[4]!r}")
        
    doc.close()

if __name__ == '__main__':
    main()
