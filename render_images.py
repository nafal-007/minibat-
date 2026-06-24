import fitz
import os

def render_pdf(pdf_path, output_dir, prefix):
    print(f"Rendering {pdf_path} to {output_dir}...")
    doc = fitz.open(pdf_path)
    os.makedirs(output_dir, exist_ok=True)
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=150)
        if len(doc) == 1:
            out_name = f"{prefix}_tagged.png"
        else:
            out_name = f"{prefix}_page_{i}.png"
        out_path = os.path.join(output_dir, out_name)
        pix.save(out_path)
        print(f"  Saved page {i} to {out_path}")
    doc.close()

def main():
    render_pdf(r"tagg\last 5 pages.pdf", "tagg", "last 5 pages")
    render_pdf(r"tagedd\last 6 pages.pdf", "tagedd", "last 6 pages")

if __name__ == '__main__':
    main()
