import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p_proj = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21.pdf"
    p_sample = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    
    for name, path in [("proj 21.pdf", p_proj), ("sample tagged pdf.pdf", p_sample)]:
        print(f"\n===== WORDS IN {name} (PAGE 0) =====")
        doc = fitz.open(path)
        page = doc[0]
        words = page.get_text("words")
        print(f"Total words: {len(words)}")
        for i in range(min(100, len(words))):
            w = words[i]
            # w: (x0, y0, x1, y1, "text", block_no, line_no, word_no)
            print(f"{i:03d}: bbox=({w[0]:.1f}, {w[1]:.1f}, {w[2]:.1f}, {w[3]:.1f}) | Text={w[4]!r}")
        doc.close()

if __name__ == '__main__':
    main()
