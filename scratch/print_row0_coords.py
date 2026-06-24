import json
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    
    with open(json_path, encoding='utf-8') as f:
        data = json.load(f)
        
    tables = []
    for kid in data.get("Kids", []):
        if isinstance(kid, dict) and kid.get("Type") == "Table":
            tables.append(kid)
            
    # Table 7 is John Williams (index 7 in tables list)
    table_jw = tables[7]
    tr_node = table_jw.get("Kids", [])[0]
    
    print("=== John Williams Row 0 Words and Coords ===")
    words = []
    def get_words(n):
        if isinstance(n, dict):
            if "Words" in n:
                words.extend(n["Words"])
            for k in n.get("Kids", []):
                get_words(k)
    get_words(tr_node)
    
    words.sort(key=lambda w: w["X"])
    for w in words:
        print(f"X={w['X']:.2f}, W={w['W']:.2f}, Text={repr(w['Text'])}")

if __name__ == '__main__':
    main()
