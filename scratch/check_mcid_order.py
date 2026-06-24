import json
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    
    with open(json_path, encoding='utf-8') as f:
        data = json.load(f)
        
    mcids = []
    def get_mcids(node):
        if isinstance(node, dict):
            pg = node.get("Page", -1)
            mc = node.get("MCID", -1)
            if pg == 1 and mc != -1:
                mcids.append((mc, [w["Text"] for w in node.get("Words", [])]))
            for k in node.get("Kids", []):
                if isinstance(k, dict):
                    get_mcids(k)
                elif isinstance(k, int) and pg == 1:
                    mcids.append((k, []))
                    
    get_mcids(data)
    print("Page 1 MCIDs in tree traversal order:")
    for mc, txts in mcids[:30]:
        print(f"MCID {mc}: {txts}")

if __name__ == '__main__':
    main()
