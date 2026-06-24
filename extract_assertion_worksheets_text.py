import fitz

def extract_worksheets_text():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\Pages from Assertion 21-2_tagged_fixed.pdf"
    doc = fitz.open(pdf_path)
    
    col_centers = [50.0, 115.0, 165.0, 230.0, 300.0, 355.0, 405.0, 455.0, 505.0, 575.0, 640.0, 700.0]
    
    with open("worksheets_clean_values.py", "w", encoding="utf-8") as f:
        f.write("# Clean worksheets data\n\n")
        f.write("WORKSHEETS_DATA = {\n")
        
        # We need worksheet data for:
        # Page 0 (indices 0, 1, 2): John Williams, William Payne, Robb Liguori
        # Page 1 (indices 3, 4, 5): Armin Kobilus, Patrick Mercado, Andrew Wagner
        # Wait, in Pages from Assertion 21-2.pdf:
        # Page 0 (p_idx=0) has John Williams (ws=0), William Payne (ws=1), Robb Liguori (ws=2)
        # Page 1 (p_idx=1) has Armin Kobilus (ws=0), Patrick Mercado (ws=1), Andrew Wagner (ws=2)
        for p_idx in [0, 1]:
            page = doc[p_idx]
            words = page.get_text("words")
            
            for ws_idx in range(3):
                ws_start = 88 if ws_idx == 0 else (220 if ws_idx == 1 else 350)
                # Group words into 6 rows
                rows = [[] for _ in range(6)]
                for w in words:
                    x0, y0, x1, y1, text = w[0], w[1], w[2], w[3], w[4]
                    if ws_start + 20 <= y0 < (ws_start + 130 if ws_idx < 2 else 470):
                        y_rel = y0 - ws_start
                        if y_rel < 44:
                            rows[0].append(w)
                        elif 44 <= y_rel < 56:
                            rows[1].append(w)
                        elif 56 <= y_rel < 74:
                            rows[2].append(w)
                        elif 74 <= y_rel < 91:
                            rows[3].append(w)
                        elif 91 <= y_rel < 109:
                            rows[4].append(w)
                        else:
                            rows[5].append(w)
                
                table_key = p_idx * 3 + ws_idx
                f.write(f"    {table_key}: [\n")
                
                for r_idx, r_words in enumerate(rows):
                    is_comment_row = (r_idx == 5) or any("comment" in w[4].lower() for w in r_words)
                    
                    if is_comment_row:
                        # Comment row has 1 cell (colspan=12)
                        txt = " ".join([w[4] for w in r_words]).strip()
                        if not txt:
                            txt = "Comments:"
                        f.write(f"        {repr([txt])},\n")
                    else:
                        # Regular row has 12 cells
                        cols = [[] for _ in range(12)]
                        for w in r_words:
                            x0 = w[0]
                            if x0 < 90:
                                cols[0].append(w)
                            elif 90 <= x0 < 140:
                                cols[1].append(w)
                            elif 140 <= x0 < 195:
                                cols[2].append(w)
                            elif 195 <= x0 < 265:
                                cols[3].append(w)
                            elif 265 <= x0 < 335:
                                cols[4].append(w)
                            elif 335 <= x0 < 380:
                                cols[5].append(w)
                            elif 380 <= x0 < 430:
                                cols[6].append(w)
                            elif 430 <= x0 < 480:
                                cols[7].append(w)
                            elif 480 <= x0 < 535:
                                cols[8].append(w)
                            elif 535 <= x0 < 620:
                                cols[9].append(w)
                            elif 620 <= x0 < 665:
                                cols[10].append(w)
                            else:
                                cols[11].append(w)
                                
                        row_cells = []
                        for col_idx, col_w in enumerate(cols):
                            col_w.sort(key=lambda w: w[0])
                            txt = " ".join([w[4] for w in col_w]).strip()
                            row_cells.append(txt)
                        f.write(f"        {repr(row_cells)},\n")
                f.write("    ],\n")
        f.write("}\n")
    doc.close()

if __name__ == '__main__':
    extract_worksheets_text()
