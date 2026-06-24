import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"__pycache__\last 6 pages.pdf"
    doc = fitz.open(pdf_path)
    page = doc[5]
    words = page.get_text("words")
    
    # Let's print all words grouped by X coordinate (representing lines on the rotated page)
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
    
    print(f"Page 5 has {len(lines)} lines.")
    for idx, line in enumerate(lines):
        line.sort(key=lambda w: w[1], reverse=True)
        line_str = " ".join(w[4] for w in line)
        print(f"Line {idx} (X={line[0][0]:.2f}): {line_str}")
        # Let's print details of words in some lines to see their y coordinates (horizontal on page)
        if idx in (1, 2, 6, 9, 18):
            print("  Words:")
            for w in line:
                print(f"    Text: {w[4]!r} | Bbox: ({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}, {w[3]:.2f}) | y={w[1]:.2f}")
    doc.close()

if __name__ == '__main__':
    main()
