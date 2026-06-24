import fitz

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
doc = fitz.open(pdf_path)

output_file = r"c:\Users\shahi\OneDrive\Desktop\antigravity\scratch\pdf_pages_analysis.txt"

with open(output_file, "w", encoding="utf-8") as f:
    for page_idx in range(len(doc)):
        page = doc[page_idx]
        f.write(f"\n================ PAGE {page_idx} ================\n")
        f.write(f"Size: {page.rect}\n")
        
        # Count words, text blocks, drawings, images
        words = page.get_text("words")
        blocks = page.get_text("blocks")
        images = page.get_images()
        drawings = page.get_drawings()
        
        f.write(f"Words count: {len(words)}\n")
        f.write(f"Blocks count: {len(blocks)}\n")
        f.write(f"Images count: {len(images)}\n")
        f.write(f"Drawings count: {len(drawings)}\n")
        
        # Categorize page
        if len(words) == 0:
            f.write("Category: Blank / Non-OCR Page\n")
        elif page_idx in range(0, 9) and page_idx != 3:
            f.write("Category: Form / Monitoring Parameter Report Table\n")
        elif page_idx == 3:
            f.write("Category: Memo Document\n")
        elif page_idx in (9, 10):
            f.write("Category: Well Locations Text\n")
        elif page_idx in range(11, 15):
            f.write("Category: Map (Drawings/Graphics)\n")
        elif page_idx in range(15, 20):
            f.write("Category: Report Text / Paragraphs\n")
        elif page_idx in range(20, 25):
            f.write("Category: Bibliography List\n")
            
        f.write("\nSample Text blocks:\n")
        for b in blocks[:15]:
            # block: (x0, y0, x1, y1, "text", block_no, block_type)
            f.write(f"Block {b[5]} type {b[6]} bbox {b[0:4]}:\n{repr(b[4])}\n")

print(f"Successfully analyzed pages and saved summary to {output_file}")
