import fitz
import os

def main():
    pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\4 pages_tagged.pdf"
    output_dir = r"C:\Users\shahi\OneDrive\Desktop\antigravity\scratch\rendered_pages"
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Opening {pdf_path}...")
    doc = fitz.open(pdf_path)
    
    for p_idx in range(len(doc)):
        page = doc[p_idx]
        pix = page.get_pixmap(dpi=150)
        out_path = os.path.join(output_dir, f"4_pages_page_{p_idx}.png")
        pix.save(out_path)
        print(f"Saved Page {p_idx} to {out_path}")
            
    doc.close()
    print("Done rendering pages.")

if __name__ == '__main__':
    main()
