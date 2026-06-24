import fitz
import sys
import os

# Adjust path to import tag_last6_new
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from tag_last6_new import get_matching_span, get_col_idx

def main():
    doc = fitz.open(r"new pdf\LAST 6_original.pdf")
    for p_idx in (0, 1, 2, 3):
        page = doc[p_idx]
        words = page.get_text("words")
        text_dict = page.get_text("dict")
        spans = []
        for b in text_dict["blocks"]:
            if "lines" in b:
                for l in b["lines"]:
                    for s in l["spans"]:
                        spans.append(s)
        
        diff_count = 0
        print(f"=== Page {p_idx} Column Mapping Differences ===")
        for w in words:
            span = get_matching_span(w, spans)
            if span and span["origin"]:
                span_y = span["origin"][1]
                col_w = get_col_idx(w[1])
                col_s = get_col_idx(span_y)
                if col_w != col_s:
                    diff_count += 1
                    # Only print first 10 per page
                    if diff_count <= 15:
                        print(f"  Word: {w[4]:<20} | w[1]: {w[1]:.2f} | span_y: {span_y:.2f} | Col(w[1]): {col_w} | Col(span_y): {col_s}")
        print(f"Total differences on Page {p_idx}: {diff_count}\n")
    doc.close()

if __name__ == '__main__':
    main()
