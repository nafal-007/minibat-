import json
import sys

def inspect_json_words():
    sys.stdout.reconfigure(encoding='utf-8')
    with open("sample_structure_perfect.json", encoding="utf-8") as f:

        data = json.load(f)
        
    words = []
    def collect_words(node):
        if isinstance(node, dict):
            if "Words" in node:
                words.extend(node["Words"])
            for kid in node.get("Kids", []):
                collect_words(kid)
    collect_words(data)
    
    print(f"Total words in JSON: {len(words)}")
    for idx, w in enumerate(words[:100]):
        print(f"{idx}: X={w['X']:.1f}, Y={w['Y']:.1f}, W={w['W']:.1f}, H={w['H']:.1f}: '{w['Text']}'")

if __name__ == "__main__":
    inspect_json_words()
