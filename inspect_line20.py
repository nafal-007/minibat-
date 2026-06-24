import fitz

def main():
    doc = fitz.open(r"__pycache__\last 6 pages.pdf")
    page = doc[5]
    words = page.get_text("words")
    line20_words = [w for w in words if abs(w[0] - 380.09) < 2.0]
    line20_words.sort(key=lambda w: w[1], reverse=True)
    print("Line 20 words:")
    for w in line20_words:
        print(f"  '{w[4]}' at y={w[1]:.2f} (x={w[0]:.2f})")
    doc.close()

if __name__ == '__main__':
    main()
