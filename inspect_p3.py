import fitz
import sys

def main():
    pdf_path = r"__pycache__\last 5 pages.pdf"
    doc = fitz.open(pdf_path)
    page = doc[0]
    words = page.get_text("words")
    
    # Sort words by X coordinate to group into columns/lines
    # fitz coordinates are (x0, y0, x1, y1, text, block_no, line_no, word_no)
    # Let's group words by their X coordinate (w[0]) with a small tolerance (e.g. 1.0)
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
            
    # Sort grouped lines by X coordinate ascending
    lines.sort(key=lambda line: line[0][0])
    
    with open("last_5_pages_layout.txt", "w", encoding="utf-8") as f:
        f.write(f"Total words: {len(words)}\n")
        f.write(f"Total grouped lines: {len(lines)}\n\n")
        
        for idx, line in enumerate(lines):
            # Sort words in each line by Y coordinate descending (left to right physically)
            line.sort(key=lambda w: w[1], reverse=True)
            line_str = " ".join(w[4] for w in line)
            f.write(f"Line {idx} (X={line[0][0]:.2f}): {line_str}\n")
            f.write("  Words details:\n")
            for w in line:
                f.write(f"    Text: {w[4]!r} | Bbox: ({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}, {w[3]:.2f}) | y={w[1]:.2f}\n")
            f.write("\n")
            
    print("Successfully wrote layout dump to last_5_pages_layout.txt")
    doc.close()

if __name__ == '__main__':
    main()
