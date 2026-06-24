import json
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure.json", 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    texts = set()
    
    def traverse(elem):
        if isinstance(elem, dict):
            if "Words" in elem and elem["Words"]:
                text = " ".join(w["Text"] for w in elem["Words"]).strip()
                if text:
                    texts.add(text)
            if "Kids" in elem:
                for kid in elem["Kids"]:
                    traverse(kid)
        elif isinstance(elem, list):
            for x in elem:
                traverse(x)
                
    traverse(data)
    
    print(f"Found {len(texts)} unique text strings in the structure tree. Here are all of them:")
    for t in sorted(texts):
        print(repr(t))

if __name__ == '__main__':
    main()
