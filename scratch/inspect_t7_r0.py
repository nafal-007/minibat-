import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open("sample_structure_perfect.json", "r", encoding="utf-8") as f:
    data = json.load(f)

tables = [k for k in data.get("Kids", []) if k.get("Type") == "Table"]
t7 = tables[7] # John Williams
row0 = t7.get("Kids", [])[0]

print("John Williams Row 0 Cells and Word Coordinates in perfect JSON:")
cells = row0.get("Kids", [])
for c_idx, cell in enumerate(cells):
    words = []
    def get_words(node):
        if "Words" in node:
            words.extend(node["Words"])
        for kid in node.get("Kids", []):
            get_words(kid)
    get_words(cell)
    txt = " ".join(w["Text"] for w in words).strip()
    if txt:
        print(f"Cell {c_idx}: {repr(txt)}")
        for w in words:
            print(f"  Word: {w['Text']} (X={w['X']}, Y={w['Y']})")
