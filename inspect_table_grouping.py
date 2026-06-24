import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"__pycache__\last 6 pages.pdf"
    doc = fitz.open(pdf_path)
    
    # We will test all pages and print the grouped rows
    tables_coords = [
        # (page_idx, table_idx, x_min, x_max)
        (0, 1, 110.0, 246.0),
        (0, 2, 290.0, 365.0),
        (1, 1, 110.0, 170.0),
        (1, 2, 200.0, 245.0),
        (1, 3, 270.0, 315.0),
        (2, 1, 110.0, 280.0),
        (3, 1, 110.0, 280.0),
        (4, 1, 130.0, 225.0),
        (4, 2, 360.0, 460.0),
        (5, 1, 110.0, 370.0)
    ]
    
    for p_idx, t_idx, x_min, x_max in tables_coords:
        print(f"\n=== Page {p_idx} Table {t_idx} (X range: {x_min} - {x_max}) ===")
        page = doc[p_idx]
        words = page.get_text("words")
        
        # Filter words in x_min..x_max, and skip headers/footers
        table_words = []
        for w in words:
            # w[0] is X, w[1] is Y
            if x_min <= w[0] <= x_max:
                if w[1] < 50.0 or w[1] > 760.0:
                    continue
                # Skip graph legend words on Page 4
                if p_idx == 4:
                    # check if it is part of graph labels by Y coord
                    y = w[1]
                    if 50.0 <= y < 130.0: # legend words are in this range
                        continue
                table_words.append(w)
                
        # Group by w[0] (row coordinate) with 5.0 tolerance
        rows = []
        for w in table_words:
            added = False
            for r in rows:
                if abs(w[0] - r[0][0]) < 5.0:
                    r.append(w)
                    added = True
                    break
            if not added:
                rows.append([w])
                
        # Sort rows by X coordinate
        rows.sort(key=lambda r: r[0][0])
        
        # Print the rows
        print(f"Grouped into {len(rows)} rows:")
        for r_idx, r in enumerate(rows):
            r.sort(key=lambda w: w[1], reverse=True)
            r_text = " | ".join(w[4] for w in r)
            print(f"  Row {r_idx} (avg X={sum(w[0] for w in r)/len(r):.2f}): {r_text}")
            
    doc.close()

if __name__ == '__main__':
    main()
