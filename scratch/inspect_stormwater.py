import fitz
import sys

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
doc = fitz.open(pdf_path)

output_file = r"c:\Users\shahi\OneDrive\Desktop\antigravity\scratch\ocr_extracted_text.txt"

with open(output_file, "w", encoding="utf-8") as f:
    f.write(f"Total pages: {len(doc)}\n")
    for page_idx in range(len(doc)):
        page = doc[page_idx]
        text = page.get_text("text")
        f.write(f"\n=================== PAGE {page_idx} (width: {page.rect.width}, height: {page.rect.height}) ===================\n")
        f.write(text)

print(f"Successfully wrote layout and text text to {output_file}")
