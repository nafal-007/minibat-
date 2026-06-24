import fitz

def inspect_layout():
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf")
    with open("layout_dump.txt", "w", encoding="utf-8") as f:
        for page_idx, page in enumerate(doc):
            f.write(f"\n================ PAGE {page_idx} ================\n")
            words = page.get_text("words")
            # Sort words primarily by top coordinate (Y), secondarily by left coordinate (X)
            # We can group words into lines first
            lines = []
            for w in words:
                x0, y0, x1, y1, text, block_no, line_no, word_no = w
                # find existing line
                found = False
                for line in lines:
                    if abs(line["y0"] - y0) < 3.0:
                        line["words"].append({"x0": x0, "x1": x1, "y0": y0, "y1": y1, "text": text})
                        # update bounding y
                        line["y0"] = min(line["y0"], y0)
                        line["y1"] = max(line["y1"], y1)
                        found = True
                        break
                if not found:
                    lines.append({
                        "y0": y0,
                        "y1": y1,
                        "words": [{"x0": x0, "x1": x1, "y0": y0, "y1": y1, "text": text}]
                    })
            lines.sort(key=lambda l: l["y0"])
            for line in lines:
                line["words"].sort(key=lambda w: w["x0"])
                w_str = " | ".join([f"{w['text']} ({w['x0']:.1f},{w['y0']:.1f})" for w in line["words"]])
                f.write(f"Y={line['y0']:.1f}: {w_str}\n")
    doc.close()

if __name__ == '__main__':
    inspect_layout()
