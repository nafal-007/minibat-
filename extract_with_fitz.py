"""
Use PyMuPDF (fitz) to extract text from first 10 pages of the OCR PDF.
This properly handles font encoding.
"""
import fitz  # PyMuPDF
import re

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"

print("Opening with PyMuPDF...")
doc = fitz.open(pdf_path)
print(f"Total pages: {len(doc)}")

for pi in range(min(10, len(doc))):
    page = doc[pi]
    print(f"\n=== PAGE {pi+1} ===")
    
    # Get text with word-level detail
    words = page.get_text("words")  # returns list of (x0, y0, x1, y1, "word", block_no, line_no, word_no)
    text_lines = {}
    for w in words:
        y = round(w[1], 0)
        if y not in text_lines:
            text_lines[y] = []
        text_lines[y].append(w[4])
    
    for y in sorted(text_lines.keys()):
        line = ' '.join(text_lines[y])
        if line.strip():
            print(f"  y={y:6.1f}: {line[:120]}")

doc.close()
