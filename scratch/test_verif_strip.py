import pikepdf
import fitz
import io

tagged_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE_tagged.pdf"
orig_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf"

# Open tagged PDF
pdf = pikepdf.Pdf.open(tagged_path)

# Delete StructTreeRoot
if '/StructTreeRoot' in pdf.Root:
    del pdf.Root.StructTreeRoot
if '/MarkInfo' in pdf.Root:
    del pdf.Root.MarkInfo

# Save to in-memory bytes
buf = io.BytesIO()
pdf.save(buf)
buf.seek(0)
pdf.close()

# Open with fitz
doc_orig = fitz.open(orig_path)
doc_temp = fitz.open("pdf", buf.read())

words_orig = [w[4] for w in doc_orig[0].get_text("words")]
words_temp = [w[4] for w in doc_temp[0].get_text("words")]

print(f"Original word count: {len(words_orig)}")
print(f"Temp word count (without StructTreeRoot): {len(words_temp)}")

if words_orig == words_temp:
    print("SUCCESS: Text streams are 100% identical when StructTreeRoot is ignored!")
else:
    print("ERROR: Text streams still mismatch!")
    for idx in range(max(len(words_orig), len(words_temp))):
        o = words_orig[idx] if idx < len(words_orig) else "<EOF>"
        t = words_temp[idx] if idx < len(words_temp) else "<EOF>"
        if o != t:
            print(f"  Mismatch at index {idx}: Original={repr(o)}, Temp={repr(t)}")
            break

doc_orig.close()
doc_temp.close()
