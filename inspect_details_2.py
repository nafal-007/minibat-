import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p_proj = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21.pdf"
    p_sample = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    
    for name, path in [("proj 21.pdf", p_proj), ("sample tagged pdf.pdf", p_sample)]:
        print(f"==========================================")
        print(f"FILE: {name}")
        print(f"==========================================")
        doc = fitz.open(path)
        for idx in range(len(doc)):
            print(f"\n--- PAGE {idx} ---")
            page = doc[idx]
            text = page.get_text()
            print(text)
        doc.close()

if __name__ == '__main__':
    main()
