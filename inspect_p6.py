import fitz
import sys

def main():
    pdf_path = r"__pycache__\last 6 pages.pdf"
    doc = fitz.open(pdf_path)
    
    with open("last_6_pages_layout.txt", "w", encoding="utf-8") as f:
        f.write(f"Total pages: {len(doc)}\n\n")
        
        for p_idx in range(len(doc)):
            page = doc[p_idx]
            words = page.get_text("words")
            
            # Group words by X coordinate (since pages have 90-degree rotation, same X = physical line)
            lines = []
            for w in words:
                added = False
                for line in lines:
                    if abs(w[0] - line[0][0]) < 1.0:
                        line.append(w)
                        added = True
                        break
                if not added:
                    lines.append([w])
                    
            lines.sort(key=lambda line: line[0][0])
            
            f.write(f"================ PAGE {p_idx} (grouped lines: {len(lines)}) ================\n")
            f.write(f"Page size: {page.rect} | Rotation: {page.rotation}\n\n")
            
            for line_idx, line in enumerate(lines):
                line.sort(key=lambda w: w[1], reverse=True)
                line_str = " ".join(w[4] for w in line)
                f.write(f"Line {line_idx} (X={line[0][0]:.2f}): {line_str}\n")
                f.write("  Words:\n")
                for w in line:
                    f.write(f"    Text: {w[4]!r} | Bbox: ({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}, {w[3]:.2f}) | y={w[1]:.2f}\n")
                f.write("\n")
            f.write("\n\n")
            
    print("Successfully wrote layout dump to last_6_pages_layout.txt")
    doc.close()

if __name__ == '__main__':
    main()
