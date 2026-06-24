import fitz
import os

def render_page(pdf_path, page_idx, out_path):
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
        return
    doc = fitz.open(pdf_path)
    page = doc[page_idx]
    pix = page.get_pixmap()
    pix.save(out_path)
    doc.close()
    print(f"Rendered {pdf_path} page {page_idx} to {out_path}")

def main():
    dir_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf"
    render_page(os.path.join(dir_path, "proj 21.pdf"), 0, "proj21_page_0.png")
    render_page(os.path.join(dir_path, "sample tagged pdf.pdf"), 0, "sample_page_0.png")

if __name__ == '__main__':
    main()
