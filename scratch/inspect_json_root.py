import json
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    
    with open(json_path, encoding='utf-8') as f:
        data = json.load(f)
        
    print(f"Total root kids: {len(data.get('Kids', []))}")
    for idx, kid in enumerate(data.get('Kids', [])):
        k_type = kid.get("Type", "Unknown")
        # count pages in descendants
        pages = set()
        def get_pages(node):
            if isinstance(node, dict):
                pg = node.get("Page", -1)
                if pg != -1:
                    pages.add(pg)
                for k in node.get("Kids", []):
                    get_pages(k)
        get_pages(kid)
        print(f"Root Kid {idx}: Type={k_type}, Pages={sorted(list(pages))}")

if __name__ == '__main__':
    main()
