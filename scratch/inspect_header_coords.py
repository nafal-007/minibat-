import json

def inspect_header_coords():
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
    
    table_0 = tables[0]
    row_1 = [r for r in table_0.get("Kids", []) if isinstance(r, dict) and r.get("Type") == "TR"][1]
    
    print("Header Cells (Row 1 of Table 0):")
    for idx, cell in enumerate(row_1.get("Kids", [])):
        # Find words of this cell to get bounding box
        words = []
        def get_words(n):
            if isinstance(n, dict):
                if "Words" in n:
                    words.extend(n["Words"])
                for k in n.get("Kids", []):
                    get_words(k)
        get_words(cell)
        
        if words:
            min_x = min(w["X"] for w in words)
            max_x = max(w["X"] + w["W"] for w in words)
            text = " ".join(w["Text"] for w in words)
            print(f"  Col {idx}: X=[{min_x:.2f}, {max_x:.2f}] Text='{text}'")
        else:
            # Maybe cell is empty but has coordinates or not
            print(f"  Col {idx}: Empty cell")

if __name__ == "__main__":
    inspect_header_coords()
