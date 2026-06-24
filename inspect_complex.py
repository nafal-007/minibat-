import fitz
import pikepdf
import json

def inspect_pdf():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf"
    doc = fitz.open(pdf_path)
    with open("inspect_output.txt", "w", encoding="utf-8") as f:
        f.write(f"Number of pages: {len(doc)}\n")
        for page_idx in range(len(doc)):
            page = doc[page_idx]
            f.write(f"\n--- Page {page_idx+1} (Rect: {page.rect}) ---\n")
            text = page.get_text("text")
            f.write("TEXT:\n")
            f.write(text)
            f.write("\nWORDS:\n")
            words = page.get_text("words")
            f.write(f"Total words: {len(words)}\n")
            for w in words:
                f.write(f"{w}\n")
    doc.close()

if __name__ == '__main__':
    inspect_pdf()
