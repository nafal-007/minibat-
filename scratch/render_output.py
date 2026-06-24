import fitz
import os

def main():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21_tagged.pdf"
    doc = fitz.open(pdf_path)
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=150)
        out_path = f"scratch/proj_21_tagged_p{i}.png"
        pix.save(out_path)
        print(f"Saved page {i} rendering to {out_path}")
    doc.close()

if __name__ == '__main__':
    main()
