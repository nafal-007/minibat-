import fitz

def inspect_words():
    doc = fitz.open("new pdf/proj 21.pdf")
    with open("scratch/proj21_words_out.txt", "w", encoding="utf-8") as out:
        for page_idx in range(len(doc)):
            out.write(f"--- PAGE {page_idx} ---\n")
            words = doc[page_idx].get_text("words")
            for w in words:
                out.write(f"x=[{w[0]:.2f}, {w[2]:.2f}], y=[{w[1]:.2f}, {w[3]:.2f}]: '{w[4]}'\n")
    doc.close()


if __name__ == "__main__":
    inspect_words()
