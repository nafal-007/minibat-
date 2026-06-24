import fitz

def dump_text():
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf")
    with open("blocks_dump.txt", "w", encoding="utf-8") as f:
        for i, page in enumerate(doc):
            f.write(f"=== Page {i} ===\n")
            blocks = page.get_text("blocks")
            for b in blocks:
                f.write(f"Block ({b[0]:.1f}, {b[1]:.1f}, {b[2]:.1f}, {b[3]:.1f}): {b[4]}\n")
            
dump_text()
