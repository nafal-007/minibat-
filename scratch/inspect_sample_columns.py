import json

def inspect_columns():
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
    print(f"Total tables found: {len(tables)}")
    
    for idx, table in enumerate(tables):
        rows = []
        def find_rows(node):
            if isinstance(node, dict):
                if node.get("Type") == "TR":
                    rows.append(node)
                for kid in node.get("Kids", []):
                    find_rows(kid)
        find_rows(table)
        print(f"Table {idx}: {len(rows)} rows")
        for r_idx, row in enumerate(rows):
            # Count cells (TH or TD)
            cells = [k for k in row.get("Kids", []) if isinstance(k, dict) and k.get("Type") in ("TH", "TD")]
            col_count = len(cells)
            # Take ColSpan into account
            total_cols_with_span = 0
            for cell in cells:
                colspan = cell.get("ColSpan", 1)
                total_cols_with_span += colspan
            print(f"  Row {r_idx}: cells count={col_count}, total with spans={total_cols_with_span}")

if __name__ == "__main__":
    inspect_columns()
