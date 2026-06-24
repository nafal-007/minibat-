import fitz

def print_detail():
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf")
    page = doc[0]
    words = page.get_text("words")
    # We inspect the words in the first worksheet area: Y between 140 and 220
    ws1_words = [w for w in words if 140 <= w[1] <= 220]
    # group by Y
    rows = []
    for w in ws1_words:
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
        print(f"Row {idx} (Y={r['y0']:.2f}):")
        for w in r["words"]:
            print(f"  X={w[0]:.2f}..{w[2]:.2f}: '{w[4]}'")

print_detail()
