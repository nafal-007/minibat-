import json
import sys

def analyze_rows():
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
    
    with open("scratch/rows_analysis_out.txt", "w", encoding="utf-8") as out:
        out.write(f"Total Tables: {len(tables)}\n")
        
        for t_idx, table in enumerate(tables):
            out.write(f"\n--- TABLE {t_idx} ---\n")
            rows = []
            def find_rows(node):
                if isinstance(node, dict):
                    if node.get("Type") == "TR":
                        rows.append(node)
                    for kid in node.get("Kids", []):
                        find_rows(kid)
            find_rows(table)
            
            for r_idx, row in enumerate(rows):
                out.write(f"  Row {r_idx}:\n")
                for c_idx, cell in enumerate(row.get("Kids", [])):
                    if not isinstance(cell, dict):
                        continue
                    colspan = cell.get("ColSpan", 1)
                    rowspan = cell.get("RowSpan", 1)
                    # get words
                    words = []
                    def get_words(n):
                        if isinstance(n, dict):
                            if "Words" in n:
                                words.extend(n["Words"])
                            for k in n.get("Kids", []):
                                get_words(k)
                    get_words(cell)
                    
                    text = " ".join(w["Text"] for w in words).strip()
                    if words:
                        min_x = min(w["X"] for w in words)
                        max_x = max(w["X"] + w["W"] for w in words)
                        out.write(f"    Cell {c_idx} (ColSpan={colspan}): X=[{min_x:.1f}, {max_x:.1f}] Text='{text}'\n")
                    else:
                        out.write(f"    Cell {c_idx} (ColSpan={colspan}): Empty\n")

if __name__ == "__main__":
    analyze_rows()


if __name__ == "__main__":
    analyze_rows()
