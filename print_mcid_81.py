import json
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure.json", 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    def find_mcid(elem, target_page, target_mcid):
        if isinstance(elem, dict):
            if elem.get("MCID") == target_mcid and elem.get("Page") == target_page:
                print(json.dumps(elem, indent=2))
            if "Kids" in elem:
                for kid in elem["Kids"]:
                    find_mcid(kid, target_page, target_mcid)
        elif isinstance(elem, list):
            for x in elem:
                find_mcid(x, target_page, target_mcid)
                
    find_mcid(data, 0, 81)

if __name__ == '__main__':
    main()
