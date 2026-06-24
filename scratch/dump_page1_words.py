import fitz

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
doc = fitz.open(pdf_path)

page = doc[1]
words = page.get_text("words")

print(f"Total words on Page 1: {len(words)}")
# Sort words by Y then X
words.sort(key=lambda w: (w[1], w[0]))

output_file = r"c:\Users\shahi\OneDrive\Desktop\antigravity\scratch\page1_words_coords.txt"
with open(output_file, "w", encoding="utf-8") as f:
    for idx, w in enumerate(words):
        f.write(f"Word {idx:03d}: bbox ({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}, {w[3]:.2f}) | Text: {repr(w[4])}\n")

print(f"Successfully wrote word coordinates to {output_file}")
