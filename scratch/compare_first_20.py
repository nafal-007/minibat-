import fitz

doc_orig = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf")
doc_new = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE_tagged.pdf")

words_orig = doc_orig[0].get_text("words")
words_new = doc_new[0].get_text("words")

print(f"Original word count: {len(words_orig)}")
print(f"Tagged word count: {len(words_new)}")

print("\nFirst 20 words of Original vs Tagged:")
for idx in range(20):
    o = words_orig[idx][4] if idx < len(words_orig) else "<EOF>"
    n = words_new[idx][4] if idx < len(words_new) else "<EOF>"
    print(f"Index {idx:02d}: Original={repr(o)} (X={words_orig[idx][0]:.1f}, Y={words_orig[idx][1]:.1f}) | Tagged={repr(n)} (X={words_new[idx][0]:.1f}, Y={words_new[idx][1]:.1f})")

doc_orig.close()
doc_new.close()
