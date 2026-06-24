import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open("sample_structure_perfect.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Find all tables
tables = [k for k in data.get("Kids", []) if k.get("Type") == "Table"]

# Let's inspect Table 6
t6 = tables[6]
print("Table 6 (Marilyn Morrison) Rows:")
for r_idx, r in enumerate(t6.get("Kids", [])):
    print(f"Row {r_idx}:")
    cells = r.get("Kids", [])
    for c_idx, c in enumerate(cells):
        words = []
        def get_words(node):
            if "Words" in node:
                words.extend(node["Words"])
            for kid in node.get("Kids", []):
                get_words(kid)
        get_words(c)
        if words:
            print(f"  Col {c_idx}: " + " ".join(w["Text"] for w in words))

# Let's also inspect Table 7 (John Williams)
t7 = tables[7]
print("\nTable 7 (John Williams) Rows:")
for r_idx, r in enumerate(t7.get("Kids", [])):
    print(f"Row {r_idx}:")
    cells = r.get("Kids", [])
    for c_idx, c in enumerate(cells):
        words = []
        def get_words(node):
            if "Words" in node:
                words.extend(node["Words"])
            for kid in node.get("Kids", []):
                get_words(kid)
        get_words(c)
        if words:
            print(f"  Col {c_idx}: " + " ".join(w["Text"] for w in words))
