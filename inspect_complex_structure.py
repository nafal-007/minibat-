import fitz

def match_pages():
    with open("pages_structure.txt", "w", encoding="utf-8") as f:
        for name in ["complex.pdf", "Pages from Assertion 21-2.pdf", "Pages from Assertion last.pdf", "Pages from Assertion 21.pdf"]:
            path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\\" + name if name != "Pages from Assertion 21.pdf" else r"c:\Users\shahi\OneDrive\Desktop\antigravity\\" + name
            try:
                doc = fitz.open(path)
                f.write(f"=== {name} ({len(doc)} pages) ===\n")
                for i, page in enumerate(doc):
                    text = page.get_text("text").strip().replace("\n", " ")
                    f.write(f"  Page {i}: {len(text)} chars | words: {len(page.get_text('words'))} | Start: '{text[:100]}'\n")
                doc.close()
            except Exception as e:
                f.write(f"Error loading {name}: {e}\n")

match_pages()
