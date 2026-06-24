import fitz

def extract_table_data():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf"
    doc = fitz.open(pdf_path)
    
    with open("table_extracted.txt", "w", encoding="utf-8") as f:
        for page_idx in range(len(doc)):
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
            
            # For each row, group words by column X boundaries:
            # Col 0: Name (X < 145)
            # Col 1: Date (145 <= X < 200)
            # Col 2..5: empty
            # Col 6: M&IE Total (515 <= X < 545)
            # Col 7: Lodging (545 <= X < 610)
            # Col 8: Miles (610 <= X < 645)
            # Col 9: Rate (645 <= X < 685)
            # Col 10: Cost (685 <= X)
            for idx, r in enumerate(rows):
                r_w = r["words"]
                r_w.sort(key=lambda w: w["X"])
                
                cols = [[] for _ in range(11)]
                for w in r_w:
                    x = w["X"]
                    if x < 145:
                        cols[0].append(w)
                    elif 145 <= x < 200:
                        cols[1].append(w)
                    elif 515 <= x < 545:
                        cols[6].append(w)
                    elif 545 <= x < 610:
                        cols[7].append(w)
                    elif 610 <= x < 645:
                        cols[8].append(w)
                    elif 645 <= x < 685:
                        cols[9].append(w)
                    elif 685 <= x:
                        cols[10].append(w)
                        
                col_texts = []
                for col_idx, col in enumerate(cols):
                    txt = " ".join([w["Text"] for w in col])
                    col_texts.append(f"Col{col_idx}: '{txt}'")
                
                f.write(f"Row {idx} (Y={r['y0']:.1f}): " + " | ".join(col_texts) + "\n")
                
    doc.close()

if __name__ == '__main__':
    extract_table_data()
