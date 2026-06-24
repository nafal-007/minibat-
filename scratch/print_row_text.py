import fitz

def print_row_text():
    doc = fitz.open("new pdf/proj 21.pdf")
    page = doc[0]
    words = page.get_text("words")
    # Filter words in Y range [150, 175]
    row_words = [w for w in words if 150 <= w[1] <= 175]
    row_words.sort(key=lambda w: w[0])
    print("Words in Daniel Machin's area (Y in [150, 175]):")
    for w in row_words:
        print(f"  X=[{w[0]:.2f}, {w[2]:.2f}], Y=[{w[1]:.2f}, {w[3]:.2f}]: '{w[4]}'")
    doc.close()

if __name__ == "__main__":
    print_row_text()
