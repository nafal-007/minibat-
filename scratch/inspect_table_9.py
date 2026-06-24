import json
import sys

def main():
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
    
    table_9 = tables[9]
    print(f"Table 9 has {len(table_9.get('Kids', []))} rows.")
    for r_idx, row in enumerate(table_9.get("Kids", [])):
        if not isinstance(row, dict) or row.get("Type") != "TR":
            continue
        print(f"Row {r_idx}:")
        for c_idx, cell in enumerate(row.get("Kids", [])):
            if not isinstance(cell, dict):
                print(f"  Cell {c_idx}: {cell} (not a dict)")
                continue
            words = []
            def get_words(n):
                if isinstance(n, dict):
                    if "Words" in n:
                        words.extend(n["Words"])
                    for k in n.get("Kids", []):
                        get_words(k)
            get_words(cell)
            text = " ".join(w["Text"] for w in words).strip()
            print(f"  Cell {c_idx}: Type={cell.get('Type')}, Text='{text}', ColSpan={cell.get('ColSpan')}, RowSpan={cell.get('RowSpan')}")

if __name__ == '__main__':
    main()
