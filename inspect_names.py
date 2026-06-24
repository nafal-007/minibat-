import fitz

def inspect_names():
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf")
    for page_idx in range(len(doc)):
        print(f"=== Page {page_idx} ===")
        words = doc[page_idx].get_text("words")
        # filter words in the first column: X < 150
        col1_words = [w for w in words if w[0] < 150]
        # group words by Y coordinate (within 5 units)
        lines = []
        for w in col1_words:
            x0, y0, x1, y1, text, block_no, line_no, word_no = w
            found = False
            for line in lines:
                if abs(line["y0"] - y0) < 5.0:
                    line["words"].append(w)
                    line["y0"] = min(line["y0"], y0)
                    line["y1"] = max(line["y1"], y1)
                    found = True
                    break
            if not found:
                lines.append({"y0": y0, "y1": y1, "words": [w]})
        lines.sort(key=lambda l: l["y0"])
        for line in lines:
            line["words"].sort(key=lambda w: w[0])
            txt = " ".join([w[4] for w in line["words"]])
            print(f"Y={line['y0']:.2f}..{line['y1']:.2f}: {txt} (X range: {line['words'][0][0]:.1f}..{line['words'][-1][2]:.1f})")

inspect_names()
