import json
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    
    with open(json_path, encoding='utf-8') as f:
        data = json.load(f)
        
    kid = data.get('Kids', [])[7]
    print("Kid 7 Type:", kid.get("Type"))
    
    # Let's count rows on page 0 and rows on page 1
    rows = kid.get("Kids", [])
    print(f"Total Rows in Kid 7: {len(rows)}")
    
    for r_idx, r in enumerate(rows):
        if isinstance(r, dict):
            # check page of descendants of r
            pages = set()
            def get_pages(n):
                if isinstance(n, dict):
                    pg = n.get("Page", -1)
                    if pg != -1:
                        pages.add(pg)
                    for k in n.get("Kids", []):
                        get_pages(k)
            get_pages(r)
            # get name or text
            txt = ""
            def get_txt(node):
                nonlocal txt
                if "Words" in node:
                    txt += " " + " ".join(w["Text"] for w in node["Words"])
                for k in node.get("Kids", []):
                    if isinstance(k, dict):
                        get_txt(k)
            get_txt(r)
            txt = txt.strip()
            print(f"  Row {r_idx}: Pages={sorted(list(pages))}, text={repr(txt[:40])}")

if __name__ == '__main__':
    main()
