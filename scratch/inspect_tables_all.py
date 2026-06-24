import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open("sample_structure_perfect.json", "r", encoding="utf-8") as f:
    data = json.load(f)

tables = [k for k in data.get("Kids", []) if k.get("Type") == "Table"]

for t_idx in range(6, 13):
    t = tables[t_idx]
    row0 = t.get("Kids", [])[0]
    print(f"Table {t_idx} Row 0:")
    cells = row0.get("Kids", [])
    for c_idx in range(min(5, len(cells))):
        words = []
        def get_words(node):
            if "Words" in node:
                words.extend(node["Words"])
            for kid in node.get("Kids", []):
                get_words(kid)
        get_words(cells[c_idx])
        txt = " ".join(w["Text"] for w in words).strip()
        print(f"  Col {c_idx}: {repr(txt)}")
