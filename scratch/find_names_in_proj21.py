import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21.pdf")
    for page_idx in range(len(doc)):
        print(f"\n================ PAGE {page_idx} ================")
        page = doc[page_idx]
        words = page.get_text("words")
        # Let's filter words that have x0 < 200.0 (where Name and Position are)
        # Group them by line (similar y coordinate within 5.0 units)
        lines = []
        for w in words:
            x0, y0, x1, y1, text = w[0], w[1], w[2], w[3], w[4]
            if x0 < 180.0:  # Name and Position columns
                added = False
                for line in lines:
                    if abs(line["y"] - y0) < 5.0:
                        line["words"].append(w)
                        added = True
                        break
                if not added:
                    lines.append({"y": y0, "words": [w]})
        
        lines.sort(key=lambda l: l["y"])
        for line in lines:
            line["words"].sort(key=lambda w: w[0])
            text_str = " ".join(w[4] for w in line["words"])
            x_min = min(w[0] for w in line["words"])
            x_max = max(w[2] for w in line["words"])
            print(f"Y={line['y']:.2f} (X={x_min:.2f}..{x_max:.2f}): {text_str!r}")
            
    doc.close()

if __name__ == '__main__':
    main()
