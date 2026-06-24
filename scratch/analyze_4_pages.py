import fitz
import json

def main():
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\4 pages.pdf")
    layout_data = []
    
    for page_idx in range(len(doc)):
        page = doc[page_idx]
        words = page.get_text("words")
        # w is (x0, y0, x1, y1, text, block_no, line_no, word_no)
        page_words = []
        for w in words:
            page_words.append({
                "x0": w[0],
                "y0": w[1],
                "x1": w[2],
                "y1": w[3],
                "text": w[4]
            })
        layout_data.append({
            "page_idx": page_idx,
            "width": page.rect.width,
            "height": page.rect.height,
            "words": page_words
        })
        
    with open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\scratch\4_pages_layout.json", "w", encoding="utf-8") as f:
        json.dump(layout_data, f, indent=2, ensure_ascii=False)
        
    print("Exported 4_pages_layout.json successfully.")

if __name__ == '__main__':
    main()
