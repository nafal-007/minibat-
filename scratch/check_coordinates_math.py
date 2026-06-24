import fitz
import sys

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
                    
    def get_matching_span(w, spans):
        best_span = None
        max_overlap = -1.0
        for s in spans:
            s_bbox = s["bbox"]
            x_overlap = max(0, min(w[2], s_bbox[2]) - max(w[0], s_bbox[0]))
            y_overlap = max(0, min(w[3], s_bbox[3]) - max(w[1], s_bbox[1]))
            overlap = x_overlap * y_overlap
            if overlap > max_overlap:
                max_overlap = overlap
                best_span = s
        if max_overlap <= 0:
            min_dist = float('inf')
            w_center = ((w[0] + w[2])/2, (w[1] + w[3])/2)
            for s in spans:
                s_bbox = s["bbox"]
                s_center = ((s_bbox[0] + s_bbox[2])/2, (s_bbox[1] + s_bbox[3])/2)
                dist = (w_center[0] - s_center[0])**2 + (w_center[1] - s_center[1])**2
                if dist < min_dist:
                    min_dist = dist
                    best_span = s
        return best_span

    # We will test drawing the words with the new formula
    # And then we will simulate fitz's extraction from those coordinates.
    # Wait, the best way to verify is to see if x_pdf matches the original PDF's Tm values!
    # Let's print the computed x_pdf, y_pdf for a few words
    for i in range(15):
        w = words[i]
        span = get_matching_span(w, spans)
        x_pdf = 792.0 - float(w[3])
        y_pdf = 612.0 - float(span["origin"][0]) if span else 612.0 - float(w[0])
        print(f"Word: {w[4]:<20} | x_pdf: {x_pdf:.2f} | y_pdf: {y_pdf:.2f} | bbox: ({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}, {w[3]:.2f})")
        
    doc.close()

if __name__ == '__main__':
    main()
