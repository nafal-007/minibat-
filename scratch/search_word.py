import json
import sys

def search_word():
    sys.stdout.reconfigure(encoding='utf-8')
    with open("sample_structure_perfect.json", encoding="utf-8") as f:
        data = json.load(f)
        
    def search_node(node, path="Root"):
        if isinstance(node, dict):
            if "Words" in node:
                for w in node["Words"]:
                    if w.get("Text") in ["pes", "pro", "pi", "Ç.n"]:
                        print(f"Found {w.get('Text')} at {path}: Type={node.get('Type')}, ColSpan={node.get('ColSpan')}, Alt={node.get('Alt')}")
                        break
            for idx, kid in enumerate(node.get("Kids", [])):
                search_node(kid, f"{path} -> {node.get('Type', 'None')}[{idx}]")

    search_node(data)

if __name__ == "__main__":
    search_word()
