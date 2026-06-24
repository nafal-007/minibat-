import fitz

def extract_rendered():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\Pages from Assertion 21-2_tagged_fixed.pdf"
    doc = fitz.open(pdf_path)
    
    with open("assertion_rendered.txt", "w", encoding="utf-8") as f:
        for page_idx in [4, 5]:
            f.write(f"\n================ PAGE {page_idx} ================\n")
            page = doc[page_idx]
            words = page.get_text("words")
            
            # Sort and group words by Y coordinate
            rows = []
            for w in words:
                x0, y0, x1, y1, text, block_no, line_no, word_no = w
                found = False
                for r in rows:
                    if abs(r["y0"] - y0) < 4.0:
                        r["words"].append({
                            "Text": text,
                            "X": x0,
                            "Y": y0,
                            "W": x1 - x0,
                            "H": y1 - y0
                        })
                        r["y0"] = min(r["y0"], y0)
                        r["y1"] = max(r["y1"], y1)
                        found = True
                        break
                if not found:
                    rows.append({
                        "y0": y0,
                        "y1": y1,
                        "words": [{
                            "Text": text,
                            "X": x0,
                            "Y": y0,
                            "W": x1 - x0,
                            "H": y1 - y0
                        }]
                    })
            rows.sort(key=lambda r: r["y0"])
            
            for idx, r in enumerate(rows):
                r_w = r["words"]
                r_w.sort(key=lambda w: w["X"])
                txt = "  |  ".join([f"{w['Text']} (X:{w['X']:.1f})" for w in r_w])
                f.write(f"Row {idx} (Y={r['y0']:.1f}): {txt}\n")
                
    doc.close()

if __name__ == '__main__':
    extract_rendered()
