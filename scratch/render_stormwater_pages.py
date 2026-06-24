import fitz
import os

def main():
    pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\Stormwater_Master_Plan_1993-2_Part7.pdf"
    output_dir = r"C:\Users\shahi\OneDrive\Desktop\antigravity\scratch\rendered_pages"
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Opening {pdf_path}...")
    doc = fitz.open(pdf_path)
    
    pages_to_render = [0, 1, 3, 11, 15]
    for p_idx in pages_to_render:
        if p_idx < len(doc):
            page = doc[p_idx]
            pix = page.get_pixmap(dpi=150)
            out_path = os.path.join(output_dir, f"stormwater_page_{p_idx}.png")
            pix.save(out_path)
            print(f"Saved Page {p_idx} to {out_path}")
            
    doc.close()
    print("Done rendering pages.")

if __name__ == '__main__':
    main()
