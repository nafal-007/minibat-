import fitz
import sys
from tag_last6_new import get_matching_span, get_col_idx

def main():
    doc = fitz.open(r"new pdf\LAST 6_original.pdf")
    page = doc[0]
    words = page.get_text("words")
    
    text_dict = page.get_text("dict")
    spans = []
    for b in text_dict["blocks"]:
        if "lines" in b:
            for l in b["lines"]:
                for s in l["spans"]:
                    spans.append(s)
                    
    # Find words in the first data row: e.g. containing "912828C85"
    # Or let's just inspect the column headers
    print("=== Column Headers Mapping ===")
    header_words = [w for w in words if w[0] < 125.0] # headers are at the top, so portrait x is small (x < 125)
    
    # Group by x
    lines = []
    for w in header_words:
        added = False
        for line in lines:
            if abs(w[0] - line[0][0]) < 1.0:
                line.append(w)
                added = True
                break
        if not added:
            lines.append([w])
            
    lines.sort(key=lambda line: line[0][0])
    
    for line_idx, line in enumerate(lines):
        line.sort(key=lambda w: w[1], reverse=True)
        print(f"Line {line_idx} (x={line[0][0]:.2f}):")
        for w in line:
            span = get_matching_span(w, spans)
            y_val_span = span["origin"][1] if (span and span["origin"]) else w[1]
            col_span = get_col_idx(y_val_span)
            col_word = get_col_idx(w[1])
            print(f"  Word: {w[4]:<20} | w[1]: {w[1]:.2f} | span_y: {y_val_span:.2f} | Mapped Col (span_y): {col_span} | Mapped Col (w[1]): {col_word}")
            
    doc.close()

if __name__ == '__main__':
    main()
