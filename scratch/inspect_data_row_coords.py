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
    
    table_1 = tables[1]
    rows = [r for r in table_1.get("Kids", []) if isinstance(r, dict) and r.get("Type") == "TR"]
    
    print("=== Table 1 All Rows Word X Coordinates ===")
    for r_idx, row_node in enumerate(rows):
        words = []
        def get_words(n):
            if isinstance(n, dict):
                if "Words" in n:
                    words.extend(n["Words"])
                for k in n.get("Kids", []):
                    get_words(k)
        get_words(row_node)
        
        words.sort(key=lambda w: w["X"])
        print(f"\nRow {r_idx}:")
        for w in words:
            print(f"  text={w['Text']:<15} | X: {w['X']:.2f} | W: {w['W']:.2f}")

if __name__ == '__main__':
    main()
