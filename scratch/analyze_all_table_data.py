import fitz
import re

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
doc = fitz.open(pdf_path)

output_file = r"c:\Users\shahi\OneDrive\Desktop\antigravity\scratch\all_extracted_tables.txt"

col_bounds = [0, 35, 105, 170, 240, 310, 370, 490, 560]

def get_col_idx(x):
    for idx in range(len(col_bounds) - 1):
        if col_bounds[idx] <= x < col_bounds[idx+1]:
            return idx
    return 7

with open(output_file, "w", encoding="utf-8") as f:
    for page_idx in (1, 2, 4, 5, 6, 7, 8):
        page = doc[page_idx]
        words = page.get_text("words")
        f.write(f"\n================ PAGE {page_idx} ================\n")
        
        # We group words into lines by Y coordinate
        # Let's group words with Y tolerance of 5.0
        lines_dict = {}
        for w in words:
            # Table data is generally between Y=210 and Y=620
            if 210 <= w[1] <= 620:
                y_center = (w[1] + w[3]) / 2.0
                found = False
                for y_group in lines_dict.keys():
                    if abs(y_center - y_group) < 6.0:
                        lines_dict[y_group].append(w)
                        found = True
                        break
                if not found:
                    lines_dict[y_center] = [w]
                    
        # Sort lines by Y coordinate ascending
        sorted_y = sorted(lines_dict.keys())
        
        f.write("Extracted Grid Rows:\n")
        for y in sorted_y:
            line_words = lines_dict[y]
            # Group words in line by column index
            cols = [[] for _ in range(8)]
            for w in line_words:
                col_idx = get_col_idx((w[0] + w[2])/2.0)
                cols[col_idx].append(w)
                
            cols_str = []
            for col in cols:
                col.sort(key=lambda w: w[0])
                cols_str.append(" ".join([w[4] for w in col]))
                
            f.write(f"  Y={y:5.1f} | " + " | ".join([f"{idx}:{repr(s)}" for idx, s in enumerate(cols_str)]) + "\n")

print(f"Successfully wrote extracted tables to {output_file}")
