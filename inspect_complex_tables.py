import fitz

def inspect_tables():
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf")
    with open("tables_inspection.txt", "w", encoding="utf-8") as f:
        for page_idx in range(len(doc)):
            f.write(f"\n===== Page {page_idx} =====\n")
            words = doc[page_idx].get_text("words")
            # group words by Y within 3.0
            lines = []
            for w in words:
                x0, y0, x1, y1, text, block_no, line_no, word_no = w
                found = False
                for line in lines:
                    if abs(line["y0"] - y0) < 3.0:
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
                txt_parts = []
                for w in line["words"]:
                    txt_parts.append(f"{w[4]} ({w[0]:.1f})")
                f.write(f"Y={line['y0']:.1f}: " + " | ".join(txt_parts) + "\n")
    doc.close()

inspect_tables()
