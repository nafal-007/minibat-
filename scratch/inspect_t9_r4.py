import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open("sample_structure_perfect.json", "r", encoding="utf-8") as f:
    data = json.load(f)

tables = [k for k in data.get("Kids", []) if k.get("Type") == "Table"]
t9 = tables[9] # Patrick Mercado
row4 = t9.get("Kids", [])[4]

print("Patrick Mercado Row 4 Words in perfect JSON:")
cells = row4.get("Kids", [])
for c_idx, cell in enumerate(cells):
    print(f"Cell {c_idx}:")
    words = []
    def get_words(node):
        if "Words" in node:
            words.extend(node["Words"])
        for kid in node.get("Kids", []):
            get_words(kid)
    get_words(cell)
    for w in words:
        print(f"  Word: {w['Text']} (X={w['X']}, Y={w['Y']})")
