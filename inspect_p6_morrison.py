import fitz

def print_morrison():
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf")
    page = doc[1]
    words = page.get_text("words")
    # words with Y < 80
    m_words = [w for w in words if w[1] < 80]
    m_words.sort(key=lambda w: (w[1], w[0]))
    for w in m_words:
        print(f"X={w[0]:.1f}..{w[2]:.1f}, Y={w[1]:.1f}..{w[3]:.1f}: '{w[4]}'")
    doc.close()

print_morrison()
