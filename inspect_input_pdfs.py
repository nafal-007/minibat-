import fitz
import pikepdf
import os

def inspect_pdf(name, path):
    print(f"=== Inspecting {name} ===")
    print(f"Path: {path}")
    if not os.path.exists(path):
        print("File does not exist!")
        return
    
    doc_fitz = fitz.open(path)
    print(f"Number of pages (fitz): {len(doc_fitz)}")
    for i, page in enumerate(doc_fitz):
        text = page.get_text()
        rect = page.rect
        images = page.get_images()
        print(f"Page {i}: size={rect.width}x{rect.height}, native text length={len(text)}, images count={len(images)}")
        if len(text) > 0:
            print(f"--- Sample text (first 200 chars) ---")
            print(text[:200])
            print(f"------------------------------------")
    doc_fitz.close()
    
    pdf = pikepdf.Pdf.open(path)
    if '/StructTreeRoot' in pdf.Root:
        print("StructTreeRoot: Present")
        # Let's count some structure types
        root = pdf.Root.StructTreeRoot
        if '/K' in root:
            kids = root.K
            print(f"Root kids count: {len(kids) if isinstance(kids, pikepdf.Array) else 1}")
    else:
        print("StructTreeRoot: NOT Present")
    pdf.close()
    print("\n")

def main():
    dir_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf"
    inspect_pdf("proj 21.pdf", os.path.join(dir_path, "proj 21.pdf"))
    inspect_pdf("sample tagged pdf.pdf", os.path.join(dir_path, "sample tagged pdf.pdf"))

if __name__ == '__main__':
    main()
