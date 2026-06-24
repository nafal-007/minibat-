import fitz

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
doc = fitz.open(pdf_path)

output_file = r"c:\Users\shahi\OneDrive\Desktop\antigravity\scratch\tables_columns_analysis.txt"

with open(output_file, "w", encoding="utf-8") as f:
    for page_idx in (1, 2, 4, 5, 6, 7, 8):
        page = doc[page_idx]
        words = page.get_text("words")
        f.write(f"\n================ PAGE {page_idx} ================\n")
        f.write(f"Total words: {len(words)}\n")
        
        # Look at words between Y=210 and Y=550 (the table rows area)
        table_words = [w for w in words if 210 <= w[1] <= 600]
        table_words.sort(key=lambda w: w[0]) # sort by X coordinate
        
        # Print a sample of words at different X coordinates to see their distribution
        f.write("Word distributions along X-coordinate:\n")
        for w in table_words[:50]:
            f.write(f"  X0={w[0]:5.1f} | Y0={w[1]:5.1f} | Text={w[4]!r}\n")

print(f"Successfully wrote tables columns analysis to {output_file}")
