import json
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    
    with open(json_path, encoding='utf-8') as f:
        data = json.load(f)
        
    # Traverse and find all Table elements that contain Page 1 elements
    table_index = 0
    
    def check_p1(n):
        if isinstance(n, dict):
            if n.get("Page", -1) == 1:
                return True
            for k in n.get("Kids", []):
                if check_p1(k):
                    return True
        return False

    for kid in data.get("Kids", []):
        if check_p1(kid) and kid.get("Type") == "Table":
            table_index += 1
            print(f"\n--- Table {table_index} ---")
            rows = kid.get("Kids", [])
            print(f"Total Rows (TR): {len(rows)}")
            for r_idx, r in enumerate(rows):
                if isinstance(r, dict) and r.get("Type") == "TR":
                    cells = r.get("Kids", [])
                    print(f"  Row {r_idx}: contains {len(cells)} cells")
                    # Let's print the ColSpan / RowSpan of cells if present
                    spans_info = []
                    for c_idx, cell in enumerate(cells):
                        c_type = cell.get("Type", "Cell")
                        c_span = cell.get("ColSpan", 1)
                        r_span = cell.get("RowSpan", 1)
                        # get text
                        txt = ""
                        def get_txt(node):
                            nonlocal txt
                            if "Words" in node:
                                txt += " " + " ".join(w["Text"] for w in node["Words"])
                            for k in node.get("Kids", []):
                                if isinstance(k, dict):
                                    get_txt(k)
                        get_txt(cell)
                        txt = txt.strip()
                        spans_info.append(f"{c_type}[col={c_span},row={r_span},txt={repr(txt[:15])}]")
                    print(f"    Cells: {', '.join(spans_info)}")

if __name__ == '__main__':
    main()
