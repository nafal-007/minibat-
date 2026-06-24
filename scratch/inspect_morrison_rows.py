import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open("sample_structure_perfect.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Find all tables
tables = [k for k in data.get("Kids", []) if k.get("Type") == "Table"]

t6 = tables[6]
for r_idx in [4, 5]:
    print(f"Row {r_idx}:")
    row_node = t6.get("Kids", [])[r_idx]
    def dump_node(node, depth=0):
        indent = "  " * depth
        if "Words" in node and node["Words"]:
            for w in node["Words"]:
                print(f"{indent}Word: {w['Text']} (X={w['X']}, Y={w['Y']})")
        if "Kids" in node:
            for kid in node["Kids"]:
                dump_node(kid, depth + 1)
    dump_node(row_node)
