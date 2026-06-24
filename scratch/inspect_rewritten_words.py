import fitz
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from tag_59_60_pdf import get_matching_span, get_font_res

def main():
    doc = fitz.open(r"new pdf\59-60_original.pdf")
    page = doc[0]
    words = page.get_text("words")
    text_dict = page.get_text("dict")
    spans = []
    for b in text_dict["blocks"]:
        if "lines" in b:
            for l in b["lines"]:
                for s in l["spans"]:
                    spans.append(s)
                    
    print("=== Checking computed coordinate values for Page 0 ===")
    for i, w in enumerate(words):
        span = get_matching_span(w, spans)
        font_name = span["font"] if span else "Helvetica"
        size = span["size"] if span else 9.0
        color = span["color"] if span else 0
        
        font_res = get_font_res(font_name, 0)
        x_pdf = 792.0 - float(w[3])
        y_pdf = 612.0 - float(span["origin"][0]) if (span and span["origin"]) else 612.0 - float(w[0])
        
        # Check for any invalid values
        import math
        if math.isnan(x_pdf) or math.isnan(y_pdf) or math.isinf(x_pdf) or math.isinf(y_pdf):
            print(f"INVALID: Word {i} '{w[4]}' has invalid coords: x={x_pdf}, y={y_pdf}")
            
        # Print a few words around index 35
        if 30 <= i <= 50:
            print(f"Word {i:03d} '{w[4]}': x_pdf={x_pdf:.2f}, y_pdf={y_pdf:.2f}, font={font_res}, size={size:.2f}")
            
    doc.close()

if __name__ == '__main__':
    main()
