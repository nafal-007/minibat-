import json
import sys

def inspect_table_0():
    sys.stdout.reconfigure(encoding='utf-8')
    with open("sample_structure_perfect.json", encoding="utf-8") as f:

        data = json.load(f)
        
    tables = []
    def find_tables(node):
        if isinstance(node, dict):
            if node.get("Type") == "Table":
                tables.append(node)
            for kid in node.get("Kids", []):
                find_tables(kid)
    find_tables(data)
    
    if not tables:
        print("No tables found")
        return
        
    table_0 = tables[0]
    print("Table 0 Structure:")
    for r_idx, row in enumerate(table_0.get("Kids", [])):
        if not isinstance(row, dict) or row.get("Type") != "TR":
            continue
        print(f"Row {r_idx}:")
        for c_idx, cell in enumerate(row.get("Kids", [])):
            if not isinstance(cell, dict):
                continue
            cell_type = cell.get("Type")
            colspan = cell.get("ColSpan", 1)
            rowspan = cell.get("RowSpan", 1)
            # Find all words recursively
            words = []
            def extract_words(n):
                if isinstance(n, dict):
                    if "Words" in n:
                        words.extend(n["Words"])
                    for k in n.get("Kids", []):
                        extract_words(k)
            extract_words(cell)
            text = " ".join(w["Text"] for w in words).strip()
            print(f"  Cell {c_idx} ({cell_type}, ColSpan={colspan}, RowSpan={rowspan}): '{text}'")

if __name__ == "__main__":
    inspect_table_0()
