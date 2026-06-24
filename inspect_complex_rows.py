import fitz

def print_rows():
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf")
    with open("rows_inspection.txt", "w", encoding="utf-8") as f:
        for page_idx in range(len(doc)):
            f.write(f"\n================ PAGE {page_idx} ================\n")
            page = doc[page_idx]
            words = page.get_text("words")
            # group words by Y coordinate
            rows = []
            for w in words:
                x0, y0, x1, y1, text, block_no, line_no, word_no = w
                found = False
                for r in rows:
                    if abs(r["y0"] - y0) < 4.0:
                        r["words"].append(w)
                        r["y0"] = min(r["y0"], y0)
                        r["y1"] = max(r["y1"], y1)
                        found = True
                        break
                if not found:
                    rows.append({"y0": y0, "y1": y1, "words": [w]})
            rows.sort(key=lambda r: r["y0"])
            
            for idx, r in enumerate(rows):
                r["words"].sort(key=lambda w: w[0])
                txt = "  |  ".join([f"{w[4]} (X:{w[0]:.1f})" for w in r["words"]])
                f.write(f"Row {idx} (Y={r['y0']:.1f}): {txt}\n")
    doc.close()

print_rows()
